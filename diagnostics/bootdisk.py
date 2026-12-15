"""Build a local 1.44 MB FreeDOS/Gotek diagnostic disk from a pinned upstream image.
No disk-writing command is executed. FreeDOS itself is downloaded from upstream,
not redistributed in the repository/release builder package.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import urllib.request
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'emulator'))
from fat12 import Fat12

def image(base,default='1'):
    if default not in ['1','2','3']:raise ValueError('Invalid boot menu selection')
    f=Fat12(base)
    config=f'''!FILES=30
!BUFFERS=10
MENUDEFAULT={default},5
MENU 543xVL diagnostics - PCB 007
MENU 1 - Read-only INFO and REGS; save logs (default)
MENU 2 - VRAM WRITE tests and mode changes; save logs
MENU 3 - DOS prompt, no tests
123?SHELL=\\FREEDOS\\BIN\\COMMAND.COM \\FREEDOS\\BIN /E:2048 /P=\\FDAUTO.BAT
'''
    auto='''@echo off
set PATH=A:\\;A:\\FREEDOS\\BIN
echo 543xVL diagnostics. Logs overwrite previous logs on A:.
echo Use a writable disk/image; retain a backup before running again.
if "%config%"=="3" goto prompt
echo BOOTED > BOOTED.TXT
call RUNDIAG INFO
call RUNDIAG REGS
if "%config%"=="1" goto done
call RUNDIAG AUTO
call RUNDIAG DEEP
call RUNDIAG MODES
call RUNDIAG MODETEST
call RUNDIAG BLT
call RUNDIAG BLTEXT
call RUNDIAG BIOS
:done
echo COMPLETE > DONE.TXT
echo Completed. Inspect *.RC and *.TXT; failures are NOT hidden.
echo Copy logs to another disk before reboot. DIAG543X remains available.
:prompt
echo See README.TXT. Reboot to choose another menu option.
'''
    batch='''@echo off
DIAG543X %1 > %1.TXT
if errorlevel 1 goto failed
echo PASS > %1.RC
goto end
:failed
echo FAIL > %1.RC
:end
'''
    readme='''543xVL diagnostic disk / DIAG543X 1.6
Boot menu 1 only reads INFO/REGS; logs are written to the floppy.
Menu 2 overwrites VRAM and changes display modes. Use on an idle test PC.
Menu 3 enters the DOS prompt without running tests.
Logs are overwritten on each run. Copy *.TXT and *.RC off the disk first.
DONE.TXT means the batch completed, not that all tests passed.
Every command has its own .RC file; unsupported Cirrus readback returns FAIL.
Write protection or a full disk prevents trustworthy log capture.
For Gotek/FlashFloppy use this raw 1.44 MB FAT12 IMG as a writable disk.
This is a local derivative of FreeDOS 1.4, not a hardware qualification.
FreeDOS downloads and corresponding package sources:
https://www.freedos.org/download/
https://www.ibiblio.org/pub/micro/pc-stuff/freedos/files/repositories/1.4/
Project sources: https://github.com/adsdevdoo/543xVL
'''
    for name,text in [('FDCONFIG.SYS',config),('FDAUTO.BAT',auto),('RUNDIAG.BAT',batch),('README.TXT',readme)]:
        f.write(name,text.replace('\n','\r\n').encode('ascii'))
    f.write('DIAG543X.COM',(ROOT/'diagnostics/bin/DIAG543X.COM').read_bytes())
    return bytes(f.data)

def build(output,cache,offline=False):
    cache.mkdir(parents=True,exist_ok=True)
    dep=json.loads((ROOT/'emulator/dependencies.json').read_text())['freedos.zip']
    path=cache/'freedos.zip'
    if not path.exists():
        if offline:raise FileNotFoundError(path)
        with urllib.request.urlopen(dep['url'],timeout=90) as response:path.write_bytes(response.read())
    if sha256(path.read_bytes()).hexdigest()!=dep['sha256']:raise ValueError('FreeDOS archive SHA256 mismatch')
    with ZipFile(path) as z:base=z.read(next(n for n in z.namelist() if n.lower().endswith('144m/x86boot.img')))
    if sha256(base).hexdigest()!='552f7cbb0625960c050a3e682a4d2121cc2ffdfa9dc9d592ccd49edf179333dc':raise ValueError('FreeDOS boot image mismatch')
    data=image(base);output.parent.mkdir(parents=True,exist_ok=True);output.write_bytes(data)
    manifest={'format':'543xvl-bootdisk-1','image':output.name,'bytes':len(data),'sha256':sha256(data).hexdigest(),'upstream':dep,'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in ['diagnostics/bootdisk.py','diagnostics/bin/DIAG543X.COM','emulator/fat12.py','emulator/dependencies.json']},'physical_hardware_tested':False}
    output.with_suffix('.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    return manifest
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=ROOT/'diagnostics/generated/543xVL-007.img');p.add_argument('--cache',type=Path,default=ROOT/'emulator/.cache');p.add_argument('--offline',action='store_true');a=p.parse_args()
    print(json.dumps(build(a.output,a.cache,a.offline),indent=2))
