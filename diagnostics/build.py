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
    if (stage/'DIAG543X.ASM').exists():
        for include in ['BLTEXT.INC','BLTEXT.ASM','BIOSCHK.ASM']:
            shutil.copyfile(HERE/include,stage/include)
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
    from blt_cases import cases,render
    if (HERE/'BLTEXT.INC').read_bytes()!=render(cases()).encode('ascii'):
        raise ValueError('Stale BLTEXT.INC: regenerate with diagnostics/blt_cases.py')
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
            'include_sha256':{n:sha256((HERE/n).read_bytes()).hexdigest() for n in ['BLTEXT.INC','BLTEXT.ASM','BIOSCHK.ASM']},
            'tools':{n:sha256(path.read_bytes()).hexdigest() for n,path in tools.items()},'physical_hardware_tested':False}
    if args.test:
        teststage=Path(tempfile.mkdtemp(prefix='test-',dir=work));shutil.copyfile(output/'DIAG543X.COM',teststage/'DIAG543X.COM')
        checked_tests(tools,teststage,[(name,name,0) for name in ['INFO','TEST','VBE','AUTO','MODES','MODETEST','WALK','RANDOM','MARCH','DEEP']]+[('BURN','BURN 2',0),('BAD','BURN 0',4),('OVERFLOW','BURN 70000',4),('UNKNOWN','TESTBOGUS',4),('REGSKIP','REGS',2),('BLTSKIP','BLT',2),('XTSKIP','BLTEXT',2),('BIOSSKIP','BIOS',2)])
        assert 'REGSKIP,UNSUPPORTED_CHIP' in (teststage/'REGSKIP.TXT').read_text()
        assert 'REG,' not in (teststage/'REGSKIP.TXT').read_text()
        logs={name:(teststage/name).read_text(encoding='cp437').replace('\r\n','\n') for name in ['INFO.TXT','TEST.TXT','VBE.TXT','AUTO.TXT','BURN.TXT','MODES.TXT','MODETEST.TXT','WALK.TXT','RANDOM.TXT','MARCH.TXT','DEEP.TXT']}
        assert 'PASS:' in logs['TEST.TXT'],logs
        assert 'PASS:' in logs['VBE.TXT'],logs
        assert logs['AUTO.TXT'].count('PASS:')==2,logs
        assert all('FAIL:' not in log for log in logs.values()),logs
        assert logs['BURN.TXT'].count('RESULT,')==4 and 'SUMMARY,2,0,' in logs['BURN.TXT']
        assert 'MODE,' in logs['MODES.TXT'] and 'RESULT,MODETEST,' in logs['MODETEST.TXT']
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
        checked_tests(tools,fault,[('FAILTEST','TEST',1),('FAILVBE','VBE',1),('FAILWALK','WALK',1),('FAILRAND','RANDOM',1),('FAILMARC','MARCH',1)])
        for name in ['FAILTEST','FAILVBE','FAILWALK','FAILRAND','FAILMARC']:
            log=(fault/f'{name}.TXT').read_text(encoding='cp437');assert 'FAIL: mismatching words' in log
            (output/f'{name.lower()}.txt').write_text(log,encoding='utf8')
        for define,name,command,code in [('INJECT_BIOS_ERROR','BIOSFAIL','VBE',3),('INJECT_ABORT','ABORT','BURN 2',5),('INJECT_NO_GRAPHICS','NOMODES','MODETEST',2),('INJECT_BANK_WRAP','BANKWRAP','VBE',3),('INJECT_FIRST_MODE_WRAP','FALLBACK','VBE',0)]:
            special=Path(tempfile.mkdtemp(prefix=name.lower()+'-',dir=work))
            for file in ['DIAG543X.ASM','TASM.EXE','LINK.EXE','EXE2BIN.EXE']:shutil.copyfile(stage/file,special/file)
            (special/'BUILD.BAT').write_bytes(batch.replace('TASM /m5','TASM /d'+define+' /m5').encode('ascii'))
            run_dos(tools,special,'call BUILD.BAT')
            assert (special/'SUCCESS.TXT').exists() and not (special/'FAILED.TXT').exists()
            checked_tests(tools,special,[(name,command,code)])
            (output/f'{name.lower()}.txt').write_text((special/f'{name}.TXT').read_text(encoding='cp437'),encoding='utf8')
        from report import parse
        assert 'RESULT,VBE,1,0107,' in (output/'fallback.txt').read_text()
        for name in ['info','test','vbe','auto','burn','modes','modetest','failtest','failvbe','skip','biosfail','abort','nomodes','walk','random','march','deep','failwalk','failrand','failmarc','bankwrap','fallback']:
            parsed=parse((output/f'{name}.txt').read_text(encoding='utf8'))
            (output/f'{name}.json').write_text(json.dumps(parsed,indent=2)+'\n',encoding='utf8')
        first=parse((output/'failtest.txt').read_text())['results'][0]
        assert (first['bank'],first['offset'],first['expected'],first['actual'],first['errors'])==(0,0,0,1,5),first
        for name in ['failwalk','failrand','failmarc']:
            parsed=parse((output/f'{name}.txt').read_text())
            assert parsed['bank_errors'] and parsed['bit_errors'] and parsed['error_samples']
            assert sum(x['errors'] for x in parsed['bank_errors'])==parsed['summary']['mismatching_words']
            assert all(x['bit']==0 for x in parsed['bit_errors'])
        assert [r['test'] for r in parse(logs['DEEP.TXT'])['results']]==['WALK','RANDOM','MARCH']
        report['emulator_tests']={'machine':'DOSBox-X svga_s3 / vgaonly','mode13_test':'PASS','banked_vram_test':'PASS','auto':'PASS',
            'unsupported_vbe':'SKIP as expected','injected_vga_and_banked_corruption':'FAIL as expected',
            'burn_two_cycles':'PASS','mode_enumeration_and_set_query':'PASS','structured_reports':'PASS',
            'injected_bios_failure_and_escape':'ERROR / ABORT as expected','invalid_arguments':'code 4 as expected','no_testable_graphics_modes':'SKIP as expected',
            'walking_random_word_march':'PASS; injected errors detected in every algorithm',
            'histogram_and_samples':'bank totals match mismatch count; injected XOR bit 0 identified',
            'bank_selection_readback':'truncated bank rejected; mode 107 fallback tested',
            'dos_return_codes_verified':[0,1,2,3,4,5]}
    (output/'build.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print('DIAG543X.COM:',len(image),'bytes;',report['sha256'])

if __name__=='__main__':main()
