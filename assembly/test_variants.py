"""Exercise population invariants and compare every supported option combination with the JS engine. Requires Node.js."""
import csv, io, itertools, json, subprocess, unittest
from pathlib import Path
import generate as g

class Variants(unittest.TestCase):
    def test_all_combinations(self):
        parts=g.source_parts(); cases=[]; expected=[]; rejected=0
        for gpu,rom,u7,dram,selector,socket,dual,feature,eeprom,led in itertools.product(
                ['5434','5430','5440'],['dip','plcc','flash'],['dw','ns'],['samsung','mosel'],['jumper','switch'],*[ [False,True] for _ in range(5)]):
            # TEST suffix is input-validation data, not a suggested part number.
            c=dict(gpu=gpu,gpu_mpn=f'CL-GD{gpu}-QC-TEST',rom=rom,u7=u7,dram=dram,socket=socket,
                   bank_select=selector,dual_bios=dual,feature=feature,eeprom=eeprom,led=led,boards=3)
            cases.append(c)
            try:r=g.generate(c,parts)
            except ValueError:expected.append(None);rejected+=1;continue
            rows={v['id']:v for v in r['rows']}
            self.assertEqual(sum(rows[k]['qty'] for k in ['U8_EPROM','U8A1_EPROM','U8_FLASH']),1)
            for ref in ['U2','U3','U4','U5']:
                self.assertEqual(rows[ref]['mpn'],g.SPEC['dram_options'][dram]['mpn'])
                self.assertEqual(rows[ref]['documents'],g.SPEC['dram_options'][dram]['documents'])
                self.assertEqual(rows[ref]['total'],3)
            memory=[r for r in g.purchase_rows(r) if r['mpn']==g.SPEC['dram_options'][dram]['mpn']]
            self.assertEqual(len(memory),1);self.assertEqual(memory[0]['total'],12)
            self.assertEqual(rows['RAS1']['qty'],int(gpu=='5434'))
            self.assertEqual(rows['RAS0']['qty'],int(gpu!='5434'))
            self.assertEqual(rows['SW1']['qty'],int(dual and selector=='switch'));self.assertEqual(rows['R104']['qty'],int(dual))
            self.assertEqual(rows['JP4']['qty'],int(dual and selector=='jumper'))
            self.assertLessEqual(rows['SW1']['qty']+rows['JP4']['qty'],1)
            self.assertEqual(rows['R103']['mpn'],'CRCW080510K0FKEAC' if rom=='flash' else 'CRCW08050000Z0EAC')
            self.assertEqual(rows['U8_socket']['qty'],int(socket and rom!='plcc'))
            self.assertEqual(rows['D3']['qty'],int(led));self.assertEqual(rows['R102']['qty'],int(led))
            self.assertEqual(rows['J2']['qty'],int(feature));self.assertEqual(rows['U11']['qty'],int(eeprom))
            self.assertEqual(rows['R5']['qty'],0);self.assertEqual(rows['Shunts']['total'],18 if dual and selector=='jumper' else 15)
            self.assertTrue(all(v['total']==v['qty']*3 for v in r['rows']))
            self.assertEqual(sum(v['total'] for v in g.purchase_rows(r)),sum(v['total'] for v in r['rows']))
            self.assertEqual(len(list(csv.reader(io.StringIO(g.csv_text(r))))),137)
            expected.append({'result':r,'purchase':g.purchase_rows(r),'csv':g.csv_text(r),'purchase_csv':g.csv_text(r,True)})
        js="""const fs=require('fs'),e=require('./engine.js'),d=JSON.parse(fs.readFileSync(0,'utf8'));
        process.stdout.write(JSON.stringify(d.cases.map(c=>{try{let r=e.generate(d.spec,d.parts,c);
        return {result:r,purchase:e.purchaseRows(r),csv:e.csv(r),purchase_csv:e.csv(r,true)}}catch(_){return null}})));"""
        run=subprocess.run(['node','-e',js],cwd=g.HERE,input=json.dumps(dict(spec=g.SPEC,parts=parts,cases=cases)),text=True,capture_output=True,check=True,encoding='utf8')
        self.assertEqual(json.loads(run.stdout),expected)
        print(f'{len(cases)} Python/JS combinations agree; {rejected} incompatible configurations rejected.')

    def test_invalid_inputs(self):
        for c in [{'dram':'V53C16256HK50'},{'dram':None},{'gpu':'5430'},{'gpu':'5440','gpu_mpn':'CL-GD5434-QC-F'},{'boards':True},{'boards':0},
                  {'boards':1001},{'boards':1.5},{'led':'false'},{'unknown':True},{'u7':'db'},
                  {'gpu_mpn':'CL-GD5434-JQC-F'},{'rom':'dip','dual_bios':True},{'rom':'flash','socket':False}]:
            with self.subTest(c=c),self.assertRaises(ValueError):g.generate(c)

    def test_default_quantities_match_source(self):
        self.assertEqual([(r['id'],r['qty']) for r in g.source_parts()],[(r['id'],r['qty']) for r in g.generate({})['rows']])
        self.assertTrue(all(r['documents'] for r in g.source_parts()))
        self.assertEqual(g.generate({}),g.generate({'dram':'samsung'}))

if __name__=='__main__':unittest.main()
