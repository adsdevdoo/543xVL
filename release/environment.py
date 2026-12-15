"""Audit dependency locks and record the actual build environment without secrets."""
from hashlib import sha256
from importlib.metadata import version,PackageNotFoundError
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
ROOT=Path(__file__).resolve().parents[1]
FILES=['release/requirements.txt','release/requirements.lock','release/python-pins.json',
       'release/package.json','release/package-lock.json','release/actions-lock.json','release/toolchain-pins.json']

def audit():
    pins=json.loads((ROOT/'release/python-pins.json').read_text())
    lock=(ROOT/'release/requirements.lock').read_text()
    if dict(re.findall(r'^([\w.-]+)==([^\s\\]+)',lock,re.M))!=pins:raise ValueError('Python lock differs from reviewed pins')
    for block in re.split(r'\n(?=[\w.-]+==)',lock):
        if '==' in block and '--hash=sha256:' not in block:raise ValueError('Missing distribution hash')
    installed={n:version(n) for n in pins}
    if installed!=pins:raise ValueError('Installed Python versions differ from the lock')
    actions=json.loads((ROOT/'release/actions-lock.json').read_text())
    workflow=(ROOT/'.github/workflows/release-checks.yml').read_text()
    for name,ref in re.findall(r'uses: actions/([\w-]+)@([^\s]+)',workflow):
        if ref!=actions[name]['sha'] or not re.fullmatch('[0-9a-f]{40}',ref):raise ValueError('Unpinned Action: '+name)
    npm=json.loads((ROOT/'release/package-lock.json').read_text())
    package=json.loads((ROOT/'release/package.json').read_text())
    if npm['packages']['']['devDependencies']!=package['devDependencies']:raise ValueError('Stale npm lock')
    for name,p in npm['packages'].items():
        if name and (not p.get('integrity','').startswith('sha512-') or not p.get('resolved','').startswith('https://registry.npmjs.org/')):raise ValueError('Unpinned npm dependency')
    return installed

def build():
    installed=audit()
    def command(args):
        try:return subprocess.check_output(args,cwd=ROOT,text=True,stderr=subprocess.DEVNULL).strip()
        except (OSError,subprocess.CalledProcessError):return None
    pins=json.loads((ROOT/'release/toolchain-pins.json').read_text())
    node=command(['node','--version'])
    if os.environ.get('GITHUB_ACTIONS')=='true':
        if platform.python_version()!=pins['python_linux'] or node!='v'+pins['node']:raise ValueError('CI runtime version differs from lock')
    report={'format':'543xvl-build-environment-1','source_commit':command(['git','rev-parse','HEAD']),
        'python':platform.python_version(),'platform':platform.platform(),'machine':platform.machine(),
        'node':node,'python_packages':installed,'pins':pins,
        'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in FILES},
        'ci':{'repository':os.environ.get('GITHUB_REPOSITORY'),'run_id':os.environ.get('GITHUB_RUN_ID'),'attempt':os.environ.get('GITHUB_RUN_ATTEMPT')},
        'physical_hardware_tested':False}
    p=ROOT/'release/generated/build-environment.json';p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
    print('PASS: dependency locks and installed Python packages; recorded build environment')
    return report
if __name__=='__main__':build()
