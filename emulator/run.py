"""Boot the unmodified rebuilt VLB ROM in isolated 86Box 6.0 / FreeDOS 1.4 VMs (Windows)."""
import argparse
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from zipfile import ZipFile
from fat12 import Fat12
ROOT=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'diagnostics'))
from report import parse
DEPENDENCIES=json.loads((HERE/'dependencies.json').read_text())
CARDS={'5434':('cl_gd5434_vlb','Cirrus Logic GD5434 (VLB) (Orchid KELVIN 64)','CL5434_Kelvin.BIN','A8'),
       '5430':('cl_gd5430_migrated_vlb','Cirrus Logic GD5430 (VLB)','orchidvlbus.bin','A0')}
COMMANDS=['INFO','REGS','AUTO','DEEP','MODES','MODETEST','BLT','BLTEXT','BIOS']
def digest(data):return sha256(data).hexdigest()
def cmos():
    b=bytearray(128)
    b[6:10]=bytes([1,1,1,0x94]);b[0xa]=0x26;b[0xb]=2;b[0xd]=0x80
    b[0x10]=0x40;b[0x14]=0x0d;b[0x32]=0x19
    for offset,value in [(0x15,640),(0x17,15360),(0x30,15360)]:struct.pack_into('<H',b,offset,value)
    # AMI's extended checksum routine covers 34..7B excluding 3E/3F.
    # A zero sum is explicitly rejected. Reserve the final byte as a seed.
    b[0x7b]=1
    b[0x2e:0x30]=sum(b[0x10:0x2e]).to_bytes(2,'big')
    b[0x3e:0x40]=(sum(b[0x34:0x3e])+sum(b[0x40:0x7c])).to_bytes(2,'big')
    return bytes(b)
def configuration(card):
    internal,section,_,_=CARDS[card]
    return f'''[General]
vid_renderer = qt_software
do_auto_pause = 0
[Machine]
machine = ami471
cpu_family = i486dx2
cpu_speed = 66666666
cpu_multi = 2
cpu_use_dynarec = 1
mem_size = 16384
time_sync = disabled
[Video]
gfxcard = {internal}
[{section}]
memory = 2
lfb_base = 0
bios = cl_gd5430_vlb
[Storage controllers]
fdc = internal
hdc = none
[Floppy and CD-ROM drives]
fdd_01_type = 35_2hd
fdd_01_fn = test.img
fdd_02_type = none
fdd_01_turbo = 1
'''
def short(path):
    buffer=ctypes.create_unicode_buffer(32768)
    if not ctypes.windll.kernel32.GetShortPathNameW(str(path),buffer,len(buffer)):raise OSError('Cannot resolve Windows path: '+str(path))
    return buffer.value
def dependency(cache,name,offline):
    path=cache/name;entry=DEPENDENCIES[name]
    if not path.exists():
        if offline:raise FileNotFoundError(path)
        print('Download',name,flush=True)
        with urllib.request.urlopen(entry['url'],timeout=90) as response:path.write_bytes(response.read())
    if digest(path.read_bytes())!=entry['sha256']:raise ValueError('Dependency hash mismatch: '+name)
    return path
def prepare_tools(cache,offline):
    cache.mkdir(parents=True,exist_ok=True)
    for name in DEPENDENCIES:dependency(cache,name,offline)
    target=cache/'86box'
    if not (target/'86Box.exe').exists():
        with ZipFile(cache/'86box.zip') as z:
            for name in z.namelist():
                dest=(target/name).resolve()
                if not dest.is_relative_to(target.resolve()):raise ValueError('Unsafe archive path')
            z.extractall(target)
    if digest((target/'86Box.exe').read_bytes())!='dc236a27e5fccb07d20a60f471e5c1252fbcd82d0505542dd8e4a15c1689e885':raise ValueError('86Box binary hash mismatch')
    with ZipFile(cache/'freedos.zip') as z:
        name=next(n for n in z.namelist() if n.lower().endswith('144m/x86boot.img'))
        base=z.read(name)
    if digest(base)!='552f7cbb0625960c050a3e682a4d2121cc2ffdfa9dc9d592ccd49edf179333dc':raise ValueError('FreeDOS boot image mismatch')
    return target,base
def floppy(base):
    f=Fat12(base)
    f.write('FDCONFIG.SYS',b'FILES=30\r\nBUFFERS=10\r\nSHELL=\\FREEDOS\\BIN\\COMMAND.COM \\FREEDOS\\BIN /E:1024 /P=\\FDAUTO.BAT\r\n')
    lines=['@echo off','echo BOOTED > BOOTED.TXT']
    for name in COMMANDS:
        lines += [f'DIAG543X {name} > {name}.TXT',f'if errorlevel 1 goto bad{name}',f'echo PASS > {name}.RC',f'goto end{name}',f':bad{name}',f'echo FAIL > {name}.RC',f':end{name}']
    lines+=['echo COMPLETE > DONE.TXT']
    f.write('FDAUTO.BAT',('\r\n'.join(lines)+'\r\n').encode('ascii'))
    f.write('DIAG543X.COM',(ROOT/'diagnostics/bin/DIAG543X.COM').read_bytes())
    return bytes(f.data)
def run_card(card,cache,tools,base,timeout,output):
    work=Path(tempfile.mkdtemp(prefix='vm-'+card+'-',dir=cache))
    roms=work/'roms';(roms/'machines/ami471').mkdir(parents=True);(roms/'video/cirruslogic').mkdir(parents=True)
    shutil.copyfile(cache/'SIS471BE.AMI',roms/'machines/ami471/SIS471BE.AMI')
    shutil.copyfile(ROOT/'rom/rebuilt/alpine-1.10b-vlb.bin',roms/'video/cirruslogic'/CARDS[card][2])
    (work/'nvr').mkdir();(work/'nvr/ami471.nvr').write_bytes(cmos())
    cfg=configuration(card);(work/'86box.cfg').write_text(cfg,encoding='ascii')
    (work/'global.cfg').write_text('[Emulator]\nvmm_disabled = 1\nconfirm_exit = 0\n',encoding='ascii')
    initial=floppy(base);(work/'test.img').write_bytes(initial)
    args=[short(tools/'86Box.exe'),'-P',short(work),'-R',short(roms),'-A',short(tools/'assets'),'-O',short(work/'global.cfg'),'-N','-W','-V','543xVL automated ROM test']
    startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=0
    print('Boot GD'+card+' VLB, 2 MiB VRAM',flush=True)
    start=time.monotonic();complete=False;last=[]
    with (work/'host.log').open('wb') as hostlog:
        process=subprocess.Popen(args,cwd=short(work),stdout=hostlog,stderr=subprocess.STDOUT,startupinfo=startup)
        try:
            while time.monotonic()-start<timeout and process.poll() is None:
                try:
                    f=Fat12((work/'test.img').read_bytes());names=[n for n,_,_,_ in f.directory() if n.endswith('.RC')]
                    if names!=last:print('GD'+card+': completed '+', '.join(names),flush=True);last=names
                    if f.read('DONE.TXT').strip()==b'COMPLETE':complete=True;break
                except (OSError,ValueError):pass
                time.sleep(1)
            if complete:time.sleep(2)
        finally:
            if process.poll() is None:process.terminate()
            process.wait(timeout=15)
    dest=output/('gd'+card+'-vlb');dest.mkdir(parents=True,exist_ok=True)
    (dest/'86box.cfg').write_text(cfg,encoding='ascii',newline='\n')
    f=Fat12((work/'test.img').read_bytes());results={}
    for name in COMMANDS:
        try:
            content=f.read(name+'.TXT');rc=f.read(name+'.RC').strip().decode('ascii')
            # Keep the exact bytes written by DOS (including FreeDOS redirection CRs).
            (dest/(name.lower()+'.txt')).write_bytes(content)
            report=parse(content.decode('cp437'));(dest/(name.lower()+'.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
            results[name]={'sha256':digest(content),'dos_rc_check':rc,'summary':report['summary']}
        except (OSError,ValueError) as e:results[name]={'error':str(e)}
    passed=complete and all(r.get('dos_rc_check')=='PASS' and r.get('summary',{}).get('exit_code')==0 for r in results.values())
    info=(dest/'info.txt').read_text(encoding='cp437') if (dest/'info.txt').exists() else ''
    passed=passed and f'CR27=0x{CARDS[card][3]}' in info and '2048 KiB' in info
    return {'card':'GD'+card+' VLB','vram_mib':2,'status':'PASS' if passed else 'FAIL','boot_complete':complete,
            'initial_floppy_sha256':digest(initial),'cmos_seed_sha256':digest(cmos()),'configuration_sha256':digest(cfg.encode()),'commands':results}
def verify(output):
    report=json.loads((output/'results.json').read_text())
    for path,digest_ in report['source_sha256'].items():
        if digest((ROOT/path).read_bytes())!=digest_:raise ValueError('Stale emulator evidence: '+path)
    if report['status']!='PASS' or len(report['runs'])!=2:raise ValueError('Both Cirrus runs must pass')
    for run in report['runs']:
        if set(run['commands'])!=set(COMMANDS):raise ValueError('Incomplete command evidence')
        directory=output/(run['card'].split()[0].lower()+'-vlb')
        if digest((directory/'86box.cfg').read_bytes())!=run['configuration_sha256']:raise ValueError('Config changed')
        for name,r in run['commands'].items():
            content=(directory/(name.lower()+'.txt')).read_bytes()
            if digest(content)!=r['sha256'] or parse(content.decode('cp437'))['summary']!=r['summary'] or r['dos_rc_check']!='PASS':raise ValueError('Invalid emulator evidence: '+name)
    return report
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache',type=Path,default=HERE/'.cache');p.add_argument('--output',type=Path,default=HERE/'evidence');p.add_argument('--timeout',type=int,default=900);p.add_argument('--offline',action='store_true');p.add_argument('--verify',action='store_true');a=p.parse_args()
    if a.verify:verify(a.output);print('PASS: fresh hash-checked Cirrus emulator evidence');return
    if os.name!='nt':p.error('Run the pinned Windows 86Box build on Windows; --verify is portable')
    a.cache=a.cache.resolve();a.output=a.output.resolve();a.output.mkdir(parents=True,exist_ok=True)
    tools,base=prepare_tools(a.cache,a.offline)
    report={'format':'543xvl-emulator-1','emulator':'86Box 6.0 build 9001','system':'AMI SiS471, i486DX2/66, 16 MiB RAM; FreeDOS 1.4','physical_hardware_tested':False,'dependencies':DEPENDENCIES,
            'source_sha256':{n:digest((ROOT/n).read_bytes()) for n in ['rom/rebuilt/alpine-1.10b-vlb.bin','diagnostics/bin/DIAG543X.COM','diagnostics/DIAG543X.ASM','diagnostics/BLTEXT.ASM','diagnostics/BLTEXT.INC','diagnostics/BIOSCHK.ASM','diagnostics/blt_cases.py','diagnostics/report.py','emulator/run.py','emulator/fat12.py','emulator/dependencies.json']},'runs':[]}
    for card in CARDS:report['runs'].append(run_card(card,a.cache,tools,base,a.timeout,a.output))
    report['status']='PASS' if all(r['status']=='PASS' for r in report['runs']) else 'FAIL'
    (a.output/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
    print(report['status']+': Cirrus emulator tests',flush=True)
    if report['status']!='PASS':raise SystemExit(1)
if __name__=='__main__':main()
