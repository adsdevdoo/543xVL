"""Verify kit paths, payload coverage, sizes and SHA-256 without extracting the ZIP."""
import argparse
from hashlib import sha256
import json
from pathlib import PurePosixPath
from zipfile import ZipFile


def verify(path):
    with ZipFile(path) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or any(PurePosixPath(n).is_absolute() or '..' in PurePosixPath(n).parts or '\\' in n or ':' in n for n in names):
            raise ValueError('Unsafe or duplicate archive paths')
        manifest = json.loads(z.read('MANIFEST.json'))
        if manifest['format'] != '543xvl-kit-1' or manifest['revision'] != '005':
            raise ValueError('Unexpected kit format/revision')
        expected = set(manifest['files']) | {'MANIFEST.json', 'SHA256SUMS'}
        if set(names) != expected:
            raise ValueError('Manifest payload coverage mismatch')
        for name, entry in manifest['files'].items():
            data = z.read(name)
            if sha256(data).hexdigest() != entry['sha256'] or len(data) != entry['bytes']:
                raise ValueError('Payload mismatch: '+name)
        lines = z.read('SHA256SUMS').decode().splitlines()
        expected_lines = [sha256(z.read(n)).hexdigest()+'  '+n for n in sorted(expected-{'SHA256SUMS'})]
        if lines != expected_lines:
            raise ValueError('SHA256SUMS mismatch')
        return manifest


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('zip');a=p.parse_args()
    verify(a.zip);print('PASS: every kit payload and manifest hash verified')
