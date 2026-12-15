"""Refresh distribution hashes for explicitly reviewed version pins from PyPI JSON."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from urllib.request import urlopen
from packaging.specifiers import SpecifierSet
HERE=Path(__file__).resolve().parent
TOOLCHAIN=json.loads((HERE/'toolchain-pins.json').read_text())
PYTHON_TARGETS=[TOOLCHAIN['python_windows'],TOOLCHAIN['python_linux']]


def one(pair):
    name,version=pair
    with urlopen(f'https://pypi.org/pypi/{name}/{version}/json',timeout=60) as r:
        data=json.load(r)
    requires=SpecifierSet(data['info'].get('requires_python') or '')
    for target in PYTHON_TARGETS:
        if not requires.contains(target):
            raise ValueError(f'{name}=={version} requires Python {requires}, incompatible with pinned {target}')
    files=[f for f in data['urls'] if not f['yanked']]
    if not files:raise ValueError('No active distribution for '+name)
    hashes=sorted({f['digests']['sha256'] for f in files})
    return name+'=='+version+' \\\n'+''.join('    --hash=sha256:'+h+(' \\\n' if i<len(hashes)-1 else '\n') for i,h in enumerate(hashes))


def main():
    pins=json.loads((HERE/'python-pins.json').read_text())
    with ThreadPoolExecutor(max_workers=4) as pool:
        entries=list(pool.map(one,sorted(pins.items())))
    (HERE/'requirements.lock').write_text('# Reviewed versions; hashes from the official PyPI release JSON.\n# Install with --require-hashes in a clean virtual environment.\n'+''.join(entries),encoding='ascii',newline='\n')
    print('Locked',len(pins),'Python distributions')


if __name__=='__main__':main()
