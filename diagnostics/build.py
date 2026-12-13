"""Build DIAG543X.COM with the project's hash-pinned TASM/LINK/EXE2BIN in DOSBox-X (Windows)."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'rom'))
import build_rom as toolchain

def run_dos(tools,stage,commands,machine='svga_s3'):
    config=(f'[sdl]\noutput=surface\n[dosbox]\nmachine={machine}\nmemsize=16\n'
            '[cpu]\ncore=normal\ncycles=max\n[mixer]\nnosound=true\n'
            '[autoexec]\nmount c .\nc:\n'+commands+'\nexit\n')
    (stage/'dosbox.conf').write_text(config,encoding='ascii')
    with (stage/'emulator.log').open('wb') as log:
        subprocess.run([str(tools['dosbox-x.exe']),'-silent','-fastlaunch','-defaultconf','-conf','dosbox.conf','-exit','-nopromptfolder'],
                       cwd=stage,stdout=log,stderr=subprocess.STDOUT,timeout=180,check=True,
                       creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)

def checked_tests(tools,stage,tests,machine='svga_s3'):
    lines=[]
    for name,command,expected in tests:
        lines.extend([f'DIAG543X {command} > {name}.TXT',f'if errorlevel {expected+1} goto bad{name}',
                      f'if not errorlevel {expected} goto bad{name}',f'echo PASS > {name}.RC',
                      f'goto end{name}',f':bad{name}',f'echo FAIL > {name}.RC',f':end{name}'])
    (stage/'RUN.BAT').write_bytes(('\r\n'.join(lines)+'\r\n').encode('ascii'))
    run_dos(tools,stage,'call RUN.BAT',machine)
    for name,_,expected in tests:
        assert (stage/f'{name}.RC').read_text().strip()=='PASS',f'{name}: unexpected DOS return code (wanted {expected})'

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--offline',action='store_true');p.add_argument('--test',action='store_true')
    args=p.parse_args();cache=HERE.parent/'rom/.tools/original'
    tools={name:toolchain.get_tool(name,cache,args.offline) for name in ['TASM.EXE','LINK.EXE','EXE2BIN.EXE','dosbox-x.exe']}
    work=HERE/'build';work.mkdir(exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='dos-',dir=work))
    for name,path in tools.items():
        if name!='dosbox-x.exe':shutil.copyfile(path,stage/name)
    shutil.copyfile(HERE/'DIAG543X.ASM',stage/'DIAG543X.ASM')
    batch=('TASM /m5 /l DIAG543X.ASM > BUILD.LOG\r\nif errorlevel 1 goto failed\r\n'
           'LINK /m /noe DIAG543X.OBJ,DIAG543X.EXE,,; >> BUILD.LOG\r\nif errorlevel 2 goto failed\r\n'
           'EXE2BIN DIAG543X.EXE DIAG543X.COM >> BUILD.LOG\r\nif errorlevel 1 goto failed\r\n'
           'echo OK > SUCCESS.TXT\r\ngoto done\r\n:failed\r\necho FAILED > FAILED.TXT\r\n:done\r\n')
    (stage/'BUILD.BAT').write_bytes(batch.encode('ascii'))
    run_dos(tools,stage,'call BUILD.BAT')
    if not (stage/'SUCCESS.TXT').exists() or (stage/'FAILED.TXT').exists():
        print((stage/'BUILD.LOG').read_text(encoding='cp437',errors='replace'))
        raise RuntimeError(f'Build failed: {stage}')
    output=HERE/'bin';output.mkdir(exist_ok=True)
    image=(stage/'DIAG543X.COM').read_bytes()
    if not 512<len(image)<60000:raise ValueError('Unexpected COM size')
    (output/'DIAG543X.COM').write_bytes(image)
    (output/'build.log').write_bytes((stage/'BUILD.LOG').read_bytes())
    report={'sha256':sha256(image).hexdigest(),'size':len(image),'source_sha256':sha256((HERE/'DIAG543X.ASM').read_bytes()).hexdigest(),
            'tools':{n:sha256(path.read_bytes()).hexdigest() for n,path in tools.items()},'physical_hardware_tested':False}
    if args.test:
        teststage=Path(tempfile.mkdtemp(prefix='test-',dir=work));shutil.copyfile(output/'DIAG543X.COM',teststage/'DIAG543X.COM')
        checked_tests(tools,teststage,[(name,name,0) for name in ['INFO','TEST','VBE','AUTO']])
        logs={name:(teststage/name).read_text(encoding='cp437').replace('\r\n','\n') for name in ['INFO.TXT','TEST.TXT','VBE.TXT','AUTO.TXT']}
        assert 'PASS:' in logs['TEST.TXT'],logs
        assert 'PASS:' in logs['VBE.TXT'],logs
        assert logs['AUTO.TXT'].count('PASS:')==2,logs
        assert all('FAIL:' not in log for log in logs.values()),logs
        for name,content in logs.items():(output/name.lower()).write_text(content,encoding='utf8')
        fallback=Path(tempfile.mkdtemp(prefix='vga-',dir=work));shutil.copyfile(output/'DIAG543X.COM',fallback/'DIAG543X.COM')
        checked_tests(tools,fallback,[('SKIP','VBE',2)],machine='vgaonly')
        skipped=(fallback/'SKIP.TXT').read_text(encoding='cp437')
        assert 'SKIP:' in skipped,skipped
        (output/'skip.txt').write_text(skipped,encoding='utf8')
        # Build a separate deliberately faulty executable; never publish it.
        fault=Path(tempfile.mkdtemp(prefix='fault-',dir=work))
        for name in ['DIAG543X.ASM','TASM.EXE','LINK.EXE','EXE2BIN.EXE']:shutil.copyfile(stage/name,fault/name)
        (fault/'BUILD.BAT').write_bytes(batch.replace('TASM /m5','TASM /dINJECT_ERROR /m5').encode('ascii'))
        run_dos(tools,fault,'call BUILD.BAT')
        assert (fault/'SUCCESS.TXT').exists() and not (fault/'FAILED.TXT').exists()
        checked_tests(tools,fault,[('FAILTEST','TEST',1),('FAILVBE','VBE',1)])
        for name in ['FAILTEST','FAILVBE']:
            log=(fault/f'{name}.TXT').read_text(encoding='cp437');assert 'FAIL: mismatching words' in log
            (output/f'{name.lower()}.txt').write_text(log,encoding='utf8')
        report['emulator_tests']={'machine':'DOSBox-X svga_s3 / vgaonly','mode13_test':'PASS','banked_vram_test':'PASS','auto':'PASS',
            'unsupported_vbe':'SKIP as expected','injected_vga_and_banked_corruption':'FAIL as expected',
            'dos_return_codes_verified':[0,1,2]}
    (output/'build.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print('DIAG543X.COM:',len(image),'bytes;',report['sha256'])

if __name__=='__main__':main()
