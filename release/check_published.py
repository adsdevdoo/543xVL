"""Check public release bytes and deployed Pages against the immutable manifest."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import time
import urllib.request
from sync_site_release import SITE_ASSETS
from verify_bundle import verify
ROOT=Path(__file__).resolve().parents[1]

def fetch(url,expected=None):
    error=None
    for attempt in range(6):
        try:
            request=urllib.request.Request(url,headers={'User-Agent':'543xVL-publication-check','Cache-Control':'no-cache'})
            with urllib.request.urlopen(request,timeout=120) as response:data=response.read()
            if expected and sha256(data).hexdigest()!=expected:raise ValueError('Hash differs: '+url)
            return data
        except (OSError,ValueError) as e:
            error=e
            if attempt<5:time.sleep(5)
    raise RuntimeError(str(error))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--assets',type=Path);p.add_argument('--output',type=Path,default=ROOT/'release/generated/published');a=p.parse_args()
    version=json.loads((ROOT/'release/version.json').read_text());tag=version['tag'];base='https://github.com/adsdevdoo/543xVL/releases/download/'+tag+'/'
    a.output.mkdir(parents=True,exist_ok=True)
    sums=fetch(base+'SHA256SUMS').decode('ascii');expected={}
    for line in sums.splitlines():
        h,n=line.split(maxsplit=1)
        if Path(n).name!=n or n in expected or len(h)!=64:raise ValueError('Unsafe release manifest')
        expected[n]=h
    if a.assets and sums!=(a.assets/'SHA256SUMS').read_text(encoding='ascii'):raise ValueError('Published manifest differs from downloaded release')
    (a.output/'SHA256SUMS').write_text(sums,encoding='ascii',newline='\n')
    for name,h in expected.items():
        content=fetch(base+name,h);target=a.output/name;target.write_bytes(content)
        if name=='543xVL-007-PCB.zip':
            from pcb_archive import inspect
            inspect(target)
        elif name.startswith('543xVL-007-') and name.endswith('.zip') and 'bootdisk' not in name:verify(target)
    from provenance import verify as verify_provenance
    provenance=verify_provenance(a.output)
    site='https://adsdevdoo.github.io/543xVL/'
    for page,asset in SITE_ASSETS.items():fetch(site+page+'?verify='+tag,expected[asset])
    homepage=fetch(site+'?verify='+tag).decode('utf8')
    if version['tooling_version'] not in homepage or 'замена не обязательна' not in homepage:raise ValueError('Stale homepage')
    report={'status':'PASS','tag':tag,'provenance':provenance,'release_assets':len(expected),'site_hash_matches':len(SITE_ASSETS),'physical_hardware_tested':False}
    (a.output/'check.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
