"""Bind reusable CAD checks to exact inputs AND output bytes, never just a path filter."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'kicad/validation/cad-evidence-007.json'
OUTPUTS=['drc.json','erc.json','jlcpcb-007.json','mechanical-007.json','manufacturing-007.json','revision-007-changes.json']

def inputs():
    names=subprocess.check_output(['git','ls-files','kicad','gerber'],cwd=ROOT,text=True,encoding='utf8').splitlines()
    return sorted(n for n in names if (n.startswith('kicad/') and '/validation/' not in n and '/renders/' not in n and not n.endswith(('.md','.pdf','.png','.svg','.step'))) or n in ['gerber/543xVL-007.csv','gerber/543xVL-007-FABRICATION.txt'])
def hashes(names):
    result={}
    for n in names:
        data=(ROOT/n).read_bytes()
        if not n.endswith('.zip') and b'\0' not in data:data=data.replace(b'\r\n',b'\n')
        result[n]=sha256(data).hexdigest()
    return result
def record():
    d=json.loads((ROOT/'kicad/validation/drc.json').read_text())
    if any(d[k] for k in ['violations','unconnected_items','schematic_parity']):raise ValueError('DRC not clean')
    if any(s['violations'] for s in json.loads((ROOT/'kicad/validation/erc.json').read_text())['sheets']):raise ValueError('ERC not clean')
    outputs=['kicad/validation/'+n for n in OUTPUTS]+['gerber/543xVL-007-U7-'+v+'.zip' for v in ['DW','NS']]
    MANIFEST.write_text(json.dumps({'format':'543xvl-cad-evidence-1','normalization':'CRLF to LF for text; ZIP bytes unchanged','inputs':hashes(inputs()),'outputs':hashes(outputs)},indent=2)+'\n',encoding='utf8',newline='\n')
def verify():
    r=json.loads(MANIFEST.read_text())
    if r['inputs']!=hashes(inputs()) or r['outputs']!=hashes(r['outputs']):raise ValueError('Stale CAD evidence; run full CAD checks')
    print('PASS: reused CAD evidence bound to unchanged inputs and outputs')
