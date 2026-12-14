import copy
from hashlib import sha256
import itertools
import json
from pathlib import Path
import struct
import sys
import unittest
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[2]
for folder in ['engineering','emulator','release','assembly']:
    sys.path.insert(0,str(ROOT/folder))
from fat12 import Fat12
from revision_diff import snapshot,compare,cam_signature
from electrical import calculate
from stencil import stencil_files
from generate import generate

class EngineeringTests(unittest.TestCase):
    def test_fat12_cross_cluster_overwrite_and_loop(self):
        raw=bytearray(1474560);struct.pack_into('<HBHBHHBHHHII',raw,11,512,1,1,2,224,2880,240,9,18,2,0,0)
        raw[510:512]=b'\x55\xaa';raw[512:515]=raw[5120:5123]=b'\xf0\xff\xff'
        f=Fat12(raw);data=bytes(range(256))*9;f.write('TEST.TXT',data);self.assertEqual(f.read('test.txt'),data)
        f.write('TEST.TXT',b'new');self.assertEqual(f.read('TEST.TXT'),b'new')
        self.assertEqual(f.data[512:5120],f.data[5120:9728]);self.assertEqual(sum(f.fat(n)!=0 for n in range(2,f.clusters+2)),1)
        f.setfat(2,3);f.setfat(3,2)
        with self.assertRaises(ValueError):list(f.chain(2))

    def test_cirrus_evidence_and_bank_regression(self):
        r=json.loads((ROOT/'emulator/evidence/results.json').read_text());self.assertEqual(r['status'],'PASS')
        self.assertEqual({x['card'] for x in r['runs']},{'GD5434 VLB','GD5430 VLB'})
        for path,digest in r['source_sha256'].items():self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(),digest,path)
        for run in r['runs']:
            for command,data in run['commands'].items():
                self.assertEqual(data['summary']['exit_code'],0);self.assertEqual(data['summary']['mismatching_words'],0)
                raw=(ROOT/'emulator/evidence'/(run['card'].split()[0].lower()+'-vlb')/(command.lower()+'.txt')).read_bytes()
                self.assertEqual(sha256(raw).hexdigest(),data['sha256'])
        self.assertEqual(json.loads((ROOT/'diagnostics/bin/bankwrap.json').read_text())['summary']['exit_code'],3)
        self.assertEqual(json.loads((ROOT/'diagnostics/bin/fallback.json').read_text())['summary']['exit_code'],0)

    def test_electrical_corners_and_unclosed_margins(self):
        report=calculate();rows={x['id']:x for x in report['calculations']};self.assertEqual(report['status'],'REVIEW_REQUIRED')
        tol=report['resistor_tolerance_with_tcr'];self.assertAlmostEqual(tol,.0145)
        calculated=rows['bank-divider']['values'];corners=[]
        for voltage,top,bottom,leak in itertools.product([4.75,5.25],[10000*(1-tol),10000*(1+tol)],[1000*(1-tol),1000*(1+tol)],[-1e-6,1e-6]):
            corners.append((voltage+top*leak)*bottom/(top+bottom))
        self.assertAlmostEqual(max(corners),calculated['low_max_v']);self.assertAlmostEqual(min(corners),calculated['low_min_v'])
        for ref in ['R33','R31','R35']:self.assertGreater(rows[ref+'-pullup']['values']['high_margin_vs_2v_v'],1)
        self.assertEqual(rows['dram-level']['values']['static_high_margin_v'],0)
        self.assertEqual(rows['vdd-drop']['status'],'CONDITIONAL')
        self.assertLessEqual(rows['vdd-drop']['values']['drop_at_0_5a_v'],.00125)
        for ref in ['R31','R35']:
            v=rows[ref+'-return-low']['values']
            self.assertLess(v['local_low_at_gpu_max_v'],.8)
            self.assertGreater(v['rejected_4k7_plus_1k_local_low_v'],.8)
        for gpu,loads in report['memory_pin_loads'].items():
            self.assertEqual(len(loads),85)
            md=[r for r in loads if r['signal'].startswith('MD')]
            self.assertEqual(len(md),64)
            self.assertTrue(all(len(r['dram_pins'])==1 for r in md))
            ras={r['signal']:len(r['dram_pins']) for r in loads if r['signal'].startswith('RAS')}
            self.assertEqual(ras,{'RAS0':0,'RAS1':4} if gpu=='5434' else {'RAS0':2,'RAS1':2})
        for path,digest in report['source_sha256'].items():self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(),digest)

    def test_mosel_margins_and_preliminary_status(self):
        r=calculate();rows={x['id']:x for x in r['calculations']}
        self.assertEqual(len(rows),24)
        v=rows['mosel-dram-level']['values']
        self.assertAlmostEqual(v['worst_series_high_margin_v'],.39910328)
        self.assertAlmostEqual(v['worst_series_low_margin_v'],.29910328)
        self.assertEqual(rows['mosel-dram-level']['status'],'CONDITIONAL')
        self.assertEqual(rows['mosel-dram-timing']['values']['ras_access_max_ns'],55)
        self.assertAlmostEqual(rows['mosel-supply']['values']['active_quad_input_w'],3.36)
        self.assertEqual(rows['mosel-supply']['values']['active_quad_ma'],640)
        self.assertAlmostEqual(rows['mosel-page-rate']['values']['page_cycles_max_mhz'],1000/28)
        self.assertEqual(rows['mosel-dram-timing']['status'],'OPEN')
        self.assertAlmostEqual(rows['mosel-dram-read']['values']['high_load_ma_upper'],.830466337,places=8)
        self.assertLess(rows['mosel-dram-read']['values']['high_load_ma_upper'],2)
        self.assertEqual(rows['dram-level']['values']['static_high_margin_v'],0)
        for choice,cap in [('samsung',28),('mosel',20)]:
            variant=r['memory_variants'][choice]
            self.assertEqual(variant['pin_functions_verified_per_device'],40)
            for gpu,loads in variant['pin_loads'].items():
                self.assertEqual(len(loads),85);self.assertEqual(max(p['dram_pin_cap_pf'] for p in loads),cap)
        self.assertEqual(r['memory_variants']['mosel']['qualification'],'CANDIDATE_PRELIMINARY')
        self.assertIn('datasheets/mosel/V53C16256SH-1998.pdf',r['source_sha256'])

    def test_schematic_endpoints_match_pcb(self):
        sch=json.loads((ROOT/'engineering/schematic-data.json').read_text(encoding='utf8'))
        board=json.loads((ROOT/'assembly/board-data.json').read_text(encoding='utf8'))
        for net,nodes in sch['nets'].items():
            a={(n['ref'],n['pin']) for n in nodes};b={(n['ref'],n['pad']) for n in board['nets'].get(net,[])}
            self.assertEqual(a,b,net)
        for symbol in sch['symbols']:
            for pin in symbol['pins']:
                if pin['net']:self.assertIn((symbol['ref'],pin['number']),{(n['ref'],n['pin']) for n in sch['nets'][pin['net']]})

    def test_revision_diff_detects_each_class_and_ignores_identity(self):
        original=snapshot((ROOT/'kicad/GD5434.kicad_pcb').read_bytes(),(ROOT/'gerber/543xVL-007.csv').read_bytes())
        self.assertTrue(all(not entries for row in compare(original,original).values() for entries in row.values()))
        changed=copy.deepcopy(original);changed['footprints']['U7']['value']='wrong';changed['nets']['/ROM_BANK'].pop();changed['holes'][0]['drill'][0]+=.1
        changed['tracks'].pop();changed['silkscreen'].pop();changed['bom'].pop(next(iter(changed['bom'])))
        delta=compare(original,changed)
        for key in ['footprints','nets','holes','tracks','silkscreen','bom']:self.assertTrue(any(delta[key].values()),key)
        with ZipFile(ROOT/'gerber/543xVL-007-U7-DW.zip') as z:
            raw=z.read('GD5434-Edge_Cuts.gm1')
        self.assertEqual(cam_signature('outline.gm1',raw),cam_signature('outline.gm1',raw.replace(b'9.0.2',b'9.0.9')))
        moved=raw.replace(b'X101854000Y-131572000',b'X101954000Y-131572000',1);self.assertNotEqual(raw,moved)
        self.assertNotEqual(cam_signature('outline.gm1',raw),cam_signature('outline.gm1',moved))

    def test_stencil_pool_fields_cover_gpu_and_through_hole_choices(self):
        base=stencil_files(generate({}))
        for gpu in ['5430','5440']:
            files=stencil_files(generate({'gpu':gpu,'gpu_mpn':'CL-GD'+gpu+'-QC-B'}))
            self.assertNotEqual(base['GD5434-F_Paste.gtp'],files['GD5434-F_Paste.gtp'])
            refs=json.loads(files['stencil.json'])['sides']['F']['references']
            self.assertIn('RAS0',refs);self.assertNotIn('RAS1',refs)
        for options in [{'feature':False},{'socket':False},{'boards':5},{'dram':'mosel'}]:
            files=stencil_files(generate(options))
            for name in base:
                if name!='stencil.json':self.assertEqual(base[name],files[name],(options,name))

if __name__=='__main__':unittest.main()
