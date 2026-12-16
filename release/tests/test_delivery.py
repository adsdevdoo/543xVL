import copy
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from zipfile import ZipFile, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parents[2]
for directory in ['release','testing','diagnostics']:
    sys.path.insert(0,str(ROOT/directory))
from bundle import build
from verify_bundle import verify
from passport import blank,validate
from report import parse
sys.path.insert(0,str(ROOT/'kicad'))
from validate_manufacturing import outline_signature


class DeliveryTests(unittest.TestCase):
    def test_outline_ignores_export_metadata_but_detects_geometry(self):
        with ZipFile(ROOT/'gerber/543xVL-004-U7-DW.zip') as z:
            original=z.read('GD5434-Edge_Cuts.gm1')
        linux=b'\n'.join(line for line in original.splitlines() if line).replace(b'9.0.2',b'9.0.9')
        self.assertEqual(outline_signature(original),outline_signature(linux))
        changed=linux.replace(b'X101854000Y-131572000',b'X101954000Y-131572000',1)
        self.assertNotEqual(outline_signature(original),outline_signature(changed))

    def test_reports_and_first_error(self):
        report=parse((ROOT/'diagnostics/bin/failtest.txt').read_text())
        self.assertEqual(report['summary']['exit_code'],1)
        self.assertEqual((report['results'][0]['expected'],report['results'][0]['actual']),(0,1))
        with self.assertRaises(ValueError):parse('PASS: no mismatching words.\n')
        with self.assertRaises(ValueError):parse('SUMMARY,0,0,1,0\nSUMMARY,0,0,1,0\n')
        self.assertEqual(parse((ROOT/'diagnostics/bin/abort.txt').read_text())['summary']['exit_code'],5)

    def test_passport_never_invents_results(self):
        p=blank('007-001',{'rom':'flash','dual_bios':True})
        validate(p)
        self.assertEqual(p['qualification'],'UNTESTED')
        self.assertTrue(all(c['status']=='NOT_RUN' for c in p['checks']))
        p['checks'][0]['status']='PASS'
        with self.assertRaises(ValueError):validate(p)
        p['checks'][0]['notes']='Visual inspection by operator, fixture photo attached separately.'
        validate(p)
        p['qualification']='REVIEWED'
        with self.assertRaises(ValueError):validate(p)

    def test_net_membership_includes_alternatives(self):
        board=json.loads((ROOT/'assembly/board-data.json').read_text(encoding='utf8'))
        for ref,fp in board['footprints'].items():
            for pad in fp['pads']:
                if pad['net']:
                    self.assertIn({'ref':ref,'pad':pad['number'],'at':pad['at'],'side':fp['side'],'through':pad['through']},board['nets'][pad['net']])
        self.assertTrue({('JP4','1'),('U8','1')} <= {(p['ref'],p['pad']) for p in board['nets']['/ROM_BANK']})
        self.assertIn(('TP2','1'),{(p['ref'],p['pad']) for p in board['nets']['GND']})

    def test_flash_kit_and_determinism(self):
        with tempfile.TemporaryDirectory() as temp:
            a,b=Path(temp)/'a.zip',Path(temp)/'b.zip'
            options={'dram':'mosel','rom':'flash','dual_bios':True,'bank_select':'jumper','u7':'ns'}
            build(options,a);build(options,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            manifest=verify(a)
            self.assertEqual(manifest['configuration']['u7'],'ns')
            with ZipFile(a) as z:
                self.assertIn('manufacturing/543xVL-007-PCB.zip',z.namelist())
                self.assertFalse(any('U7-' in n and n.endswith('.zip') for n in z.namelist()))
                image=z.read('rom/program.bin');self.assertEqual(len(image),65536);self.assertEqual(image[:32768],image[32768:])
                config=json.loads(z.read('configuration.json'));rows={r['id']:r for r in config['rows']}
                for ref in ['U2','U3','U4','U5']:self.assertEqual(rows[ref]['mpn'],'V53C16256SHK50')
                for pdf in ['mosel/V53C16256SH-1998.pdf','samsung/KM416C256B.pdf']:self.assertIn('datasheets/'+pdf,z.namelist())
                self.assertIn('Candidate only',z.read('START-HERE.md').decode())
                archived=json.loads((ROOT/'datasheets/manifest.json').read_text(encoding='utf8'))
                self.assertEqual({n[11:] for n in z.namelist() if n.startswith('datasheets/') and n.endswith('.pdf')},set(archived))
                for name,entry in archived.items():self.assertEqual(sha256(z.read('datasheets/'+name)).hexdigest(),entry['sha256'])
                self.assertNotIn('SW1',rows)
                self.assertEqual((rows['JP4']['qty'],rows['R103']['value']),(1,'10k'))
                html=z.read('assembly.html').decode();embedded=json.loads(re.search(r'<script id="assembly-data" type="application/json">(.*?)</script>',html,re.S).group(1))
                self.assertEqual(embedded['bundle_configuration']['rom'],'flash')
                self.assertIn("a.href='datasheets/'",html)
                self.assertEqual(json.loads(z.read('passport.json'))['qualification'],'UNTESTED')
            corrupt=Path(temp)/'corrupt.zip'
            with ZipFile(a) as source,ZipFile(corrupt,'w',ZIP_DEFLATED) as target:
                for name in source.namelist():target.writestr(name,b'bad' if name=='rom/program.bin' else source.read(name))
            with self.assertRaises(ValueError):verify(corrupt)

    def test_eprom_and_custom_bank_constraints(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'eprom.zip'
            build({'rom':'plcc','socket':False},path)
            with ZipFile(path) as z:
                self.assertEqual(len(z.read('rom/program.bin')),32768)
                self.assertNotIn('rom/bank1.bin',z.namelist())
            with self.assertRaises(ValueError):build({},path,bank1=ROOT/'rom/rebuilt/alpine-1.10b-vlb.bin')
            bad=Path(temp)/'bad.bin';bad.write_bytes(b'\0'*32768)
            with self.assertRaises(ValueError):build({'rom':'flash','dual_bios':True},path,bank0=bad)
            switched=Path(temp)/'switch.zip'
            with self.assertRaises(ValueError):build({'rom':'flash','dual_bios':True,'bank_select':'switch'},switched)
            build({'rom':'flash','dual_bios':True,'u7':'ns'},switched)
            with ZipFile(switched) as z:
                rows={r['id']:r for r in json.loads(z.read('configuration.json'))['rows']}
                for ref in ['U2','U3','U4','U5']:self.assertEqual(rows[ref]['mpn'],'KM416C256BJ-6')
                for pdf in ['mosel/V53C16256SH-1998.pdf','samsung/KM416C256B.pdf']:self.assertIn('datasheets/'+pdf,z.namelist())
                self.assertIn('replacement is not required',z.read('START-HERE.md').decode())
                self.assertNotIn('SW1',rows)
                self.assertEqual(rows['JP4']['qty'],1)


if __name__=='__main__':unittest.main()
