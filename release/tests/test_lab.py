import copy
from hashlib import sha256
import itertools
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'assembly'));sys.path.insert(0,str(ROOT/'diagnostics'))
from engineering.memory_paths import graph_for,shortest
from engineering.bus_logic import rom_bus,ls38
from placement import select,csv_text
from generate import generate
from report import parse

class LabTests(unittest.TestCase):
    def test_routes_split_tee_and_do_not_cross_layers_or_open_gap(self):
        def pad(at):return {'number':'1','at':at,'size':[.2,.2],'angle':0,'net':'N','shape':0,'through':False}
        b={'footprints':{'U1':{'side':'F','pads':[pad([0,0])]},'U2':{'side':'F','pads':[pad([5,6])]}},
          'copper':{'tracks':[{'net':'N','side':'F','start':[0,0],'end':[10,0],'width':.1},{'net':'N','side':'F','start':[5,0],'end':[5,6],'width':.1}],'vias':[]}}
        g,e=graph_for(b,{'N'},[]);d,ids=shortest(g,('pad','U1','1'),('pad','U2','1'));self.assertAlmostEqual(d,11)
        broken=copy.deepcopy(b);broken['copper']['tracks'][1]['start']=[5,.5]
        with self.assertRaises(ValueError):shortest(graph_for(broken,{'N'},[])[0],('pad','U1','1'),('pad','U2','1'))
        b['copper']['tracks'][1]['side']='B';b['footprints']['U2']['side']='B'
        with self.assertRaises(ValueError):shortest(graph_for(b,{'N'},[])[0],('pad','U1','1'),('pad','U2','1'))
        b['copper']['vias']=[{'net':'N','at':[5,0],'size':.2,'drill':.1}]
        self.assertAlmostEqual(shortest(graph_for(b,{'N'},[])[0],('pad','U1','1'),('pad','U2','1'))[0],11)

    def test_static_model_detects_wrong_direction_oe_and_missing_pullup(self):
        self.assertTrue(rom_bus(0,0,0)['read_path']);self.assertFalse(rom_bus(0,1,1)['contention'])
        self.assertTrue(rom_bus(0,0,0,invert_dir=True)['contention'])
        self.assertTrue(rom_bus(0,1,1,invert_oe=True)['contention'])
        self.assertEqual(ls38(0,1,1,(False,True,True))['MID1'],'X')

    def test_placement_population_no_dnp_duplicates_or_two_roms(self):
        data=json.loads((ROOT/'assembly/placement-data.json').read_text());count=0
        for gpu,rom,u7,dram,dual,eeprom,led,socket,feature in itertools.product(['5430','5434','5440'],['dip','plcc','flash'],['dw','ns'],['samsung','mosel'],*[ [False,True] for _ in range(5)]):
            try:r=generate(dict(dram=dram,gpu=gpu,gpu_mpn='CL-GD'+gpu+'-QC-F',rom=rom,u7=u7,dual_bios=dual,eeprom=eeprom,led=led,socket=socket,feature=feature))
            except ValueError:continue
            p=select(r,data);refs=[x['ref'] for x in p['rows']];count+=1
            self.assertEqual(len(refs),len(set(refs)));self.assertNotIn('SW1',refs)
            self.assertEqual('U8A1' in refs,rom=='plcc');self.assertEqual('U8' in refs,rom!='plcc')
            self.assertEqual('U11' in refs,eeprom);self.assertEqual('R104' in refs,dual)
            self.assertEqual('J2' in refs,feature);self.assertEqual('D3' in refs,led)
            self.assertNotIn('U8,',csv_text(p['rows'],True));self.assertEqual(next(x for x in p['rows'] if x['ref']=='R103')['side'],'Bottom')
        self.assertGreaterEqual(count,500)

    def test_reports_are_hash_bound_and_blt_restores_mode(self):
        for name in ['engineering/memory-paths.json','engineering/bus-logic.json','assembly/placement-data.json','diagnostics/blt-evidence/results.json']:
            r=json.loads((ROOT/name).read_text())
            for n,h in r['source_sha256'].items():self.assertEqual(sha256((ROOT/n).read_bytes()).hexdigest(),h,n)
        for gpu in ['5430','5434']:
            raw=(ROOT/f'emulator/evidence/gd{gpu}-vlb/blt.txt').read_text(encoding='cp437');r=parse(raw)
            self.assertEqual(r['blt']['completed_cases'],10);self.assertEqual(r['blt']['mode_restoration'],'PASS')
            self.assertEqual(r['summary']['exit_code'],0)
            with self.assertRaises(ValueError):parse(raw.replace('BLTRESTORE,PASS','BLTRESTORE,FAIL'))
