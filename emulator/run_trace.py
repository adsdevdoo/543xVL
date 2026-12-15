"""Boot the byte-identical VLB ROM with the pinned Linux observer, through a DOS marker."""
import argparse
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from zipfile import ZipFile
import run as bench
from fat12 import Fat12
ROOT=Path(__file__).resolve().parents[1]


def trace_card(card,cache,dependencies,binary,base,output,timeout):
    work=Path(tempfile.mkdtemp(prefix='trace-'+card+'-',dir=cache))
    roms=work/'roms';(roms/'machines/ami471').mkdir(parents=True);(roms/'video/cirruslogic').mkdir(parents=True)
    shutil.copyfile(dependencies/'SIS471BE.AMI',roms/'machines/ami471/SIS471BE.AMI')
    shutil.copyfile(ROOT/'rom/rebuilt/alpine-1.10b-vlb.bin',roms/'video/cirruslogic'/bench.CARDS[card][2])
    (work/'nvr').mkdir();(work/'nvr/ami471.nvr').write_bytes(bench.cmos())
    cfg=bench.configuration(card).replace('vid_renderer = qt_software','vid_renderer = sdl_software').replace('cpu_use_dynarec = 1','cpu_use_dynarec = 0')
    (work/'86box.cfg').write_text(cfg)
    f=Fat12(base)
    f.write('FDCONFIG.SYS',b'FILES=30\r\nBUFFERS=10\r\nSHELL=\\FREEDOS\\BIN\\COMMAND.COM \\FREEDOS\\BIN /E:1024 /P=\\FDAUTO.BAT\r\n')
    f.write('STOPMARK.COM',bytes.fromhex('BA E9 00 B0 19 EE B8 00 4C CD 21'))
    f.write('DIAG543X.COM',(ROOT/'diagnostics/bin/DIAG543X.COM').read_bytes())
    f.write('FDAUTO.BAT',b'@echo off\r\nSTOPMARK\r\nDIAG543X REGS > REGS.TXT\r\nif errorlevel 1 goto failed\r\necho PASS > DONE.TXT\r\ngoto end\r\n:failed\r\necho FAIL > DONE.TXT\r\n:end\r\n')
    initial=bytes(f.data);(work/'test.img').write_bytes(initial)
    trace=work/'rom-io.csv'
    env={**os.environ,'MK543X_TRACE':str(trace),'SDL_AUDIODRIVER':'dummy','SDL_VIDEODRIVER':'x11'}
    command=['xvfb-run','-a',str(binary),'-P',str(work),'-R',str(roms),'-N','-W']
    start=time.monotonic();done=False
    with (work/'host.log').open('wb') as log:
        process=subprocess.Popen(command,cwd=work,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        try:
            while time.monotonic()-start<timeout and process.poll() is None:
                try:
                    f=Fat12((work/'test.img').read_bytes())
                    if f.read('DONE.TXT').strip()==b'PASS':done=True;break
                except (OSError,ValueError):pass
                time.sleep(.5)
            if done:time.sleep(1)
        finally:
            # Terminate only this isolated process group (xvfb-run, Xvfb, emulator).
            import signal
            if process.poll() is None:
                os.killpg(process.pid,signal.SIGTERM)
            process.wait(timeout=15)
    if not done:raise RuntimeError('Trace boot failed; inspect '+str(work/'host.log'))
    raw=trace.read_bytes()
    if not raw.startswith(b'MK543X_IO,1\n') or not raw.endswith(b'END,DOS_MARKER\n'):
        raise ValueError('Incomplete I/O trace')
    regs=Fat12((work/'test.img').read_bytes()).read('REGS.TXT')
    parsed=bench.parse(regs.decode('cp437'))
    if parsed['summary']['exit_code']!=0:raise ValueError('REGS failed')
    dest=output/('gd'+card);dest.mkdir(parents=True,exist_ok=True)
    packed=gzip.compress(raw,mtime=0)
    (dest/'rom-io.csv.gz').write_bytes(packed);(dest/'regs.txt').write_bytes(regs)
    (dest/'86box.cfg').write_text(cfg,encoding='ascii',newline='\n')
    print('Captured GD'+card+': '+str(raw.count(b'IO,'))+' ROM I/O events',flush=True)
    return {'card':card,'trace_sha256':sha256(raw).hexdigest(),'gzip_sha256':sha256(packed).hexdigest(),'regs_sha256':sha256(regs).hexdigest(),
            'config_sha256':sha256(cfg.encode()).hexdigest(),'initial_floppy_sha256':sha256(initial).hexdigest(),
            'registers':parsed['registers'],'physical_hardware_tested':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,default=Path.home()/'.cache/543xvl-trace')
    p.add_argument('--dependencies',type=Path,default=ROOT/'emulator/.cache')
    p.add_argument('--output',type=Path,default=ROOT/'emulator/trace-evidence')
    p.add_argument('--timeout',type=int,default=300)
    p.add_argument('--offline',action='store_true')
    a=p.parse_args();a.cache=a.cache.resolve();a.output=a.output.resolve();a.output.mkdir(parents=True,exist_ok=True)
    build=json.loads((a.cache/'trace-build.json').read_text());binary=Path(build['binary'])
    if sha256(binary.read_bytes()).hexdigest()!=build['binary_sha256']:raise ValueError('Observer binary changed')
    if sha256((ROOT/'emulator/build_trace.py').read_bytes()).hexdigest()!=build['observer_source_sha256']:raise ValueError('Observer build is stale')
    a.dependencies.mkdir(parents=True,exist_ok=True)
    for name in ['freedos.zip','SIS471BE.AMI']:bench.dependency(a.dependencies,name,a.offline)
    with ZipFile(a.dependencies/'freedos.zip') as z:
        base=z.read(next(n for n in z.namelist() if n.lower().endswith('144m/x86boot.img')))
    if sha256(base).hexdigest()!='552f7cbb0625960c050a3e682a4d2121cc2ffdfa9dc9d592ccd49edf179333dc':raise ValueError('Boot image changed')
    runs=[trace_card(c,a.cache,a.dependencies,binary,base,a.output,a.timeout) for c in ['5434','5430']]
    report={'format':'543xvl-rom-trace-evidence-1','status':'PASS','physical_hardware_tested':False,
            'scope':'VGA ROM I/O during POST and boot to the explicit DOS marker; includes BIOS calls made by the system BIOS and bootloader.',
            'build':{k:v for k,v in build.items() if k!='binary'},'runs':runs,'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in [
                'emulator/build_trace.py','emulator/run_trace.py','emulator/run.py','emulator/fat12.py','emulator/dependencies.json',
                'diagnostics/bin/DIAG543X.COM','rom/rebuilt/alpine-1.10b-vlb.bin','rom/rebuilt/vlb-source-map.json']}}
    (a.output/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
    print('PASS: both original-ROM traces and post-boot REGS captures')


if __name__=='__main__':main()
