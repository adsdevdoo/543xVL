"""Pin Pages downloads to verified, immutable release assets on publication retries."""
from hashlib import sha256
from pathlib import Path
import shutil
import sys


SITE_ASSETS = {
    name: name for name in (
        'assembly.html', 'passport.html', 'schematic.html', 'rom.html',
        'troubleshooting.html', 'electrical.html', 'emulator.html',
        'revision-diff.html', 'registers.html', 'routing.html', 'simulations.html', 'cam-connectivity.html', 'tolerances.html', 'bootdisk.html', 'memory-paths.html','memory-faults.html','bus-logic.html','placement.html','compare.html','bus-timing.html','rom-trace.html','mutations.html','diagnostic-coverage.html', 'kit.html', 'kit-library.zip', 'kit-library.json',
    )
}
SITE_ASSETS.update({
    '543xVL-007-PCB.zip': '543xVL-007-PCB.zip',
    'mechanical/fit-template-007.pdf': 'fit-template-007.pdf',
    'mechanical/543xVL-007-mechanical.step': '543xVL-007-mechanical.step',
    'guide.pdf': 'assembly-guide-007.pdf',
    'worksheet.pdf': 'test-passport-007.pdf',
})


def sync(assets: Path, site: Path):
    expected = {}
    for line in (assets / 'SHA256SUMS').read_text(encoding='ascii').splitlines():
        digest, name = line.split(maxsplit=1)
        if Path(name).name != name or name in expected:
            raise ValueError('Invalid or duplicate release filename: ' + name)
        expected[name] = digest
    if set(expected) != {p.name for p in assets.iterdir() if p.is_file() and p.name != 'SHA256SUMS'}:
        raise ValueError('Release files differ from SHA256SUMS')
    for name, digest in expected.items():
        if sha256((assets / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Release checksum mismatch: ' + name)
    for page, asset in SITE_ASSETS.items():
        if asset not in expected or not (site / page).is_file():
            raise ValueError('Missing release asset or site page: ' + page)
    for page, asset in SITE_ASSETS.items():
        shutil.copyfile(assets / asset, site / page)
    print(f'Pinned {len(SITE_ASSETS)} site files to verified release assets')


if __name__ == '__main__':
    sync(Path(sys.argv[1]), Path(sys.argv[2]))
