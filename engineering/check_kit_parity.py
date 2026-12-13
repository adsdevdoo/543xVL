"""Compare browser/Python kit payloads, allowing JSON whitespace and ZIP encoding only."""
import argparse
import json
from pathlib import Path
import re
import sys
import tempfile
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'release'))
from bundle import build
from verify_bundle import verify

def equivalent(name,a,b):
    if name.endswith('.json'):
        return json.loads(a)==json.loads(b)
    if name in ['assembly.html','passport.html']:
        pattern=rb'(<script id="(?:assembly|passport)-data" type="application/json">)(.*?)(</script>)'
        aa,bb=re.search(pattern,a,re.S),re.search(pattern,b,re.S)
        if not aa or not bb:return False
        return json.loads(aa[2])==json.loads(bb[2]) and re.sub(pattern,lambda m:m[1]+m[3],a,flags=re.S)==re.sub(pattern,lambda m:m[1]+m[3],b,flags=re.S)
    return a==b

def compare(path):
    browser=verify(path)
    with tempfile.TemporaryDirectory() as temp:
        other=Path(temp)/'python.zip'
        build(browser['configuration'],other)
        with ZipFile(path) as a,ZipFile(other) as b:
            assert set(a.namelist())==set(b.namelist()),'Different payload members'
            for name in a.namelist():
                # These attest the exact serialized bytes, already checked by verify().
                if name in ['MANIFEST.json','SHA256SUMS']:continue
                assert equivalent(name,a.read(name),b.read(name)),name+' differs'
    print('PASS: browser/Python configuration payload parity',path)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('zip',type=Path);compare(p.parse_args().zip)
