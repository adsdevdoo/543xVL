"""Boot the actual public menu image in 86Box, with read-only and write-test choices."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'emulator'))
import run as bench
from bootdisk import image

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache',type=Path,default=ROOT/'emulator/.cache');p.add_argument('--offline',action='store_true');p.add_argument('--verify',action='store_true');a=p.parse_args()
    out=ROOT/'diagnostics/boot-evidence'
    names=['diagnostics/bootdisk.py','diagnostics/test_bootdisk.py','diagnostics/bin/DIAG543X.COM','emulator/run.py','emulator/fat12.py','emulator/dependencies.json']
    if a.verify:
        report=json.loads((out/'results.json').read_text())
        assert report['status']=='PASS' and len(report['runs'])==2
        for n,h in report['source_sha256'].items():assert sha256((ROOT/n).read_bytes()).hexdigest()==h,n
        for r in report['runs']:
            for command,data in r['commands'].items():
                raw=(out/('menu-'+r['menu'])/'gd5434-vlb'/(command.lower()+'.txt')).read_bytes()
                assert sha256(raw).hexdigest()==data['sha256']
                assert bench.parse(raw.decode('cp437'))['summary']==data['summary'] and data['dos_rc_check']=='PASS'
        print('PASS: boot menu evidence matches sources');return
    cache=a.cache.resolve();tools,base=bench.prepare_tools(cache,a.offline)
    report={'format':'543xvl-bootdisk-test-1','physical_hardware_tested':False,'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names},'runs':[]}
    for choice in ['1','2']:
        bench.floppy=lambda base,choice=choice:image(base,choice)
        bench.COMMANDS=['INFO','REGS'] if choice=='1' else ['INFO','REGS','AUTO','DEEP','MODES','MODETEST','BLT','BLTEXT','BIOS']
        result=bench.run_card('5434',cache,tools,base,900,out/('menu-'+choice));result['menu']=choice;report['runs'].append(result)
    report['status']='PASS' if all(r['status']=='PASS' for r in report['runs']) else 'FAIL'
    out.mkdir(exist_ok=True);(out/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(report['status'])
    if report['status']!='PASS':raise SystemExit(1)
if __name__=='__main__':main()
