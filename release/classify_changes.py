"""Conservative CI dependencies: new versions/unknown files run every check."""
import argparse
import json
from pathlib import Path
import subprocess

def classify(paths,force=False):
    dos=cad=force
    for path in paths:
        if path=='release/version.json':dos=cad=True
        elif path.endswith('.md') or path.startswith('web/'):continue
        elif path.startswith(('rom/','diagnostics/','emulator/')):dos=True
        elif path.startswith(('kicad/','gerber/','mechanical/','assembly/','datasheets/')):cad=True
        elif path.startswith(('engineering/','testing/','compatibility/','docs/')):continue
        else:dos=cad=True
    return {'dos':dos,'cad':cad,'documents':True,'changed_files':len(paths)}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base');p.add_argument('--force',action='store_true');p.add_argument('--github-output',type=Path);a=p.parse_args()
    paths=subprocess.check_output(['git','diff','--name-only',a.base,'HEAD'],text=True).splitlines() if a.base and set(a.base)!={'0'} else []
    result=classify(paths,a.force or not paths)
    if a.github_output:
        with a.github_output.open('a') as f:
            for k in ['dos','cad','documents']:f.write(k+'='+str(result[k]).lower()+'\n')
    print(json.dumps(result))
