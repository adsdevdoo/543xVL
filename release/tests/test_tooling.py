import base64
from dataclasses import asdict
from gerbonara.utils import MM
import copy
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile
from gerbonara import GerberFile
ROOT=Path(__file__).resolve().parents[2]
for folder in ['release','assembly','testing','diagnostics','compatibility']:sys.path.insert(0,str(ROOT/folder))
from stencil import stencil_files
from generate import generate
from passport import blank,validate
from report import parse
from build_matrix import record

class ToolingTests(unittest.TestCase):
    def test_stencil_dnp_and_geometry(self):
        for config in [{},{'rom':'plcc','eeprom':True,'led':False,'u7':'ns'},
                       {'rom':'flash','dual_bios':True},{'rom':'flash','dual_bios':True,'bank_select':'switch','u7':'ns'}]:
            result=generate(config);files=stencil_files(result);report=json.loads(files['stencil.json'])
            active={r['ref'] for r in result['rows'] if r['qty'] and r['ref']}
            with ZipFile(ROOT/'gerber'/result['gerber']) as z:
                self.assertEqual(files['GD5434-Edge_Cuts.gm1'],z.read('GD5434-Edge_Cuts.gm1'))
                for side,ext in [('F','gtp'),('B','gbp')]:
                    name=f'GD5434-{side}_Paste.{ext}'
                    before=GerberFile.from_string(z.read(name).decode());after=GerberFile.from_string(files[name].decode())
                    wanted=[o for o in before.objects if o.attrs['.C'][0] in active]
                    self.assertEqual(len(wanted),len(after.objects))
                    def rounded(x):
                        if isinstance(x,float):return round(x,5)
                        if isinstance(x,dict):return {k:rounded(v) for k,v in x.items()}
                        if isinstance(x,(tuple,list)):return [rounded(v) for v in x]
                        return x
                    for a,b in zip(wanted,after.objects):
                        self.assertEqual([rounded(asdict(p)) for p in a.to_primitives(unit=MM)],[rounded(asdict(p)) for p in b.to_primitives(unit=MM)])
                        for x,y in zip(sum(a.bounding_box(),()),sum(b.bounding_box(),())):self.assertAlmostEqual(x,y,places=5)
                    self.assertLessEqual(set(report['sides'][side]['references']),active)
            self.assertEqual('U8A1' in report['sides']['F']['references'],result['configuration']['rom']=='plcc')
            self.assertEqual('SW1' in report['sides']['F']['references'],result['configuration']['dual_bios'] and result['configuration']['bank_select']=='switch')
            self.assertEqual(any('R104' in side['references'] for side in report['sides'].values()),result['configuration']['dual_bios'])

    def test_copper_contains_real_geometry(self):
        b=json.loads((ROOT/'assembly/board-data.json').read_text());c=b['copper']
        self.assertEqual(len(c['tracks'])+len(c['vias']),3887)
        self.assertEqual(len(c['zones']),4)
        self.assertTrue(any(len(z['rings'])>1 for z in c['zones']))
        self.assertTrue(any(t['net']=='/ROM_BANK' for t in c['tracks']))

    def test_new_diagnostic_evidence(self):
        deep=parse((ROOT/'diagnostics/bin/deep.txt').read_text());self.assertEqual([r['test'] for r in deep['results']],['WALK','RANDOM','MARCH'])
        self.assertTrue(all(r['status']=='PASS' for r in deep['results']))
        for name in ['failwalk','failrand','failmarc']:
            r=parse((ROOT/f'diagnostics/bin/{name}.txt').read_text())
            self.assertEqual(sum(b['errors'] for b in r['bank_errors']),r['summary']['mismatching_words'])
            self.assertTrue(r['error_samples']);self.assertTrue(all(b['bit']==0 for b in r['bit_errors']))

    def test_matrix_requires_reviewed_physical_evidence(self):
        p=blank('SYNTHETIC-UNIT-TEST')
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'passport.json'
            def save():path.write_text(json.dumps(p),encoding='utf8')
            save()
            with self.assertRaises(ValueError):record(path)
            p.update(qualification='REVIEWED',date='TEST ONLY',operator='unit test',review_notes='Synthetic fixture, never publish')
            for c in p['checks']:c.update(status='PASS',notes='Synthetic unit-test fixture')
            for k in p['hardware']:p['hardware'][k]='synthetic'
            raw=(ROOT/'diagnostics/bin/deep.txt').read_bytes()
            p['diagnostics']=[dict(file='fixture.txt',sha256=sha256(raw).hexdigest(),bank=0,environment='emulator',report=parse(raw.decode()),data_base64=base64.b64encode(raw).decode())]
            p['rom_banks_sha256']['0']='a'*64;save()
            with self.assertRaises(ValueError):record(path)
            p['diagnostics'][0]['environment']='hardware';save();self.assertEqual(record(path)['status'],'REPORTED_PASS')
            p['checks'][0]['status']='FAIL';save();self.assertEqual(record(path)['status'],'REPORTED_FAILURE')
            p['checks'][0]['status']='SKIP';save();self.assertEqual(record(path)['status'],'REVIEWED_WITH_LIMITATIONS')
            p['diagnostics'][0]['data_base64']=base64.b64encode(b'bad').decode();save()
            with self.assertRaises(ValueError):record(path)

if __name__=='__main__':unittest.main()
