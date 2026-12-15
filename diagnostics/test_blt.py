"""Separate fault builds in 86Box: wrong VRAM and stuck BitBLT status must fail safely."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'emulator'))
import run as bench
from build import run_dos,toolchain
from fat12 import Fat12

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache',type=Path,default=ROOT/'emulator/.cache');p.add_argument('--offline',action='store_true');p.add_argument('--verify',action='store_true');a=p.parse_args()
    out=ROOT/'diagnostics/blt-evidence';cases=[('INJECT_BLT_ERROR','BLT',1),('INJECT_BLT_TIMEOUT','BLT',3),('INJECT_BLT_ERROR','BLTEXT',1),('INJECT_BLT_TIMEOUT','BLTEXT',3),('INJECT_VGA_ERROR','BIOS',1)];names=['diagnostics/DIAG543X.ASM','diagnostics/BLTEXT.ASM','diagnostics/BLTEXT.INC','diagnostics/BIOSCHK.ASM','diagnostics/blt_cases.py','diagnostics/test_blt.py','diagnostics/build.py','diagnostics/report.py','emulator/run.py','emulator/fat12.py','emulator/dependencies.json']
    hashes={n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names}
    if a.verify:
        r=json.loads((out/'results.json').read_text());assert r['source_sha256']==hashes and r['status']=='PASS' and len(r['runs'])==len(cases)
        for case in r['runs']:
            command=case['command'];raw=(out/case['case']/'gd5434-vlb'/(command.lower()+'.txt')).read_bytes();parsed=bench.parse(raw.decode('cp437'))
            assert sha256(raw).hexdigest()==case['commands'][command]['sha256'] and parsed['bios' if command=='BIOS' else 'blt']['mode_restoration']=='PASS'
            assert parsed['summary']['exit_code']==case['expected_exit_code']
        print('PASS: BitBLT fault evidence matches sources');return
    cache=a.cache.resolve();emulator,base=bench.prepare_tools(cache,a.offline)
    tools={n:toolchain.get_tool(n,ROOT/'rom/.tools/original',a.offline) for n in ['TASM.EXE','LINK.EXE','EXE2BIN.EXE','dosbox-x.exe']}
    original=bench.floppy;runs=[]
    for define,command,code in cases:
        bench.COMMANDS=['INFO','REGS',command];case=define+'_'+command
        with tempfile.TemporaryDirectory(prefix='blt-fault-',dir=cache) as temp:
            stage=Path(temp)
            for name,path in tools.items():
                if name!='dosbox-x.exe':shutil.copyfile(path,stage/name)
            shutil.copyfile(ROOT/'diagnostics/DIAG543X.ASM',stage/'DIAG543X.ASM')
            batch=f'TASM /d{define} /m5 DIAG543X.ASM > BUILD.LOG\r\nLINK /noe DIAG543X.OBJ,DIAG543X.EXE,,; >> BUILD.LOG\r\nEXE2BIN DIAG543X.EXE DIAG543X.COM >> BUILD.LOG\r\n'
            (stage/'BUILD.BAT').write_bytes(batch.encode());run_dos(tools,stage,'call BUILD.BAT')
            faulty=(stage/'DIAG543X.COM').read_bytes()
            assert faulty!=(ROOT/'diagnostics/bin/DIAG543X.COM').read_bytes()
            def floppy(base):
                f=Fat12(original(base));f.write('DIAG543X.COM',faulty);return bytes(f.data)
            bench.floppy=floppy
            r=bench.run_card('5434',cache,emulator,base,180,out/case)
            raw=(out/case/'gd5434-vlb'/(command.lower()+'.txt')).read_text(encoding='cp437');parsed=bench.parse(raw)
            assert r['boot_complete'] and r['status']=='FAIL' and parsed['summary']['exit_code']==code and parsed['bios' if command=='BIOS' else 'blt']['mode_restoration']=='PASS'
            assert parsed['summary']['mismatching_words']>0 if code==1 else 'BLTERROR,TIMEOUT' in raw
            r.update(case=case,command=command,expected_exit_code=code,fault_binary_sha256=sha256(faulty).hexdigest());runs.append(r)
    report={'format':'543xvl-blt-faults-1','status':'PASS','physical_hardware_tested':False,'source_sha256':hashes,'runs':runs}
    out.mkdir(exist_ok=True);(out/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
    print('PASS: injected BLT/BLTEXT corruption and timeout plus BIOS mismatch detected, mode restored')
if __name__=='__main__':main()
