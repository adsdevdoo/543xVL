"""Verify kit paths, payload coverage, sizes and SHA-256 without extracting the ZIP."""
import argparse
import csv
import io
from hashlib import sha256
import json
from pathlib import PurePosixPath
from zipfile import ZipFile


def verify_population(z,manifest):
    """Check payload relationships even when all supplied hashes are consistent."""
    config=json.loads(z.read('configuration.json'))
    placement=json.loads(z.read('manufacturing/placement/placement.json'))
    coordinates=json.loads(z.read('assembly/placement-data.json'))
    if config['configuration']!=manifest['configuration'] or placement['configuration']!=config['configuration']:
        raise ValueError('Population configuration mismatch')
    fitted={r['id']:r for r in config['rows'] if r['qty']>0}
    manual={'U8_EPROM','U8_FLASH'} if 'U8_socket' in fitted else set()
    expected_ids={n for n,r in fitted.items() if r['ref'] in coordinates['rows'] and n not in manual}
    if {r['id'] for r in placement['rows']}!=expected_ids:raise ValueError('Incomplete or DNP placement population')
    refs=set()
    for row in placement['rows']:
        expected=fitted.get(row['id'])
        if expected is None or expected['ref']!=row['ref'] or expected['mpn']!=row['mpn'] or expected['package']!=row['package']:
            raise ValueError('Placement includes DNP or incorrect population: '+row['ref'])
        if row['ref'] in refs:raise ValueError('Duplicate physical placement: '+row['ref'])
        native=coordinates['rows'][row['ref']]
        if any(row[k]!=v for k,v in native.items()):raise ValueError('Placement coordinates differ from bound CAD data')
        refs.add(row['ref'])
    for file,smd_only in [('cpl-smd.csv',True),('assembly-coordinates.csv',False)]:
        rows=list(csv.DictReader(io.StringIO(z.read('manufacturing/placement/'+file).decode('utf-8-sig'))))
        expected=[r for r in placement['rows'] if not smd_only or r['mount']=='SMD']
        if len(rows)!=len(expected) or {r['Designator'] for r in rows}!={r['ref'] for r in expected}:
            raise ValueError('Placement CSV population mismatch: '+file)
        by_ref={r['ref']:r for r in expected}
        for row in rows:
            e=by_ref[row['Designator']]
            if any(row[k]!=e[v] for k,v in [('Layer','side'),('MPN','mpn'),('Mount','mount'),('BOM ID','id')]):
                raise ValueError('Placement CSV part mismatch: '+file)
            for k,v in [('Mid X','x_mm'),('Mid Y','y_mm'),('Rotation','rotation_deg')]:
                value=row[k]
                if k!='Rotation':
                    if not value.endswith('mm'):raise ValueError('CPL coordinate unit missing')
                    value=value[:-2]
                number=float(value)
                import math
                if not math.isfinite(number) or abs(number-e[v])>0.0000011:raise ValueError('Placement CSV coordinate mismatch: '+file)


def verify(path):
    with ZipFile(path) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or any(PurePosixPath(n).is_absolute() or '..' in PurePosixPath(n).parts or '\\' in n or ':' in n for n in names):
            raise ValueError('Unsafe or duplicate archive paths')
        manifest = json.loads(z.read('MANIFEST.json'))
        if manifest['format'] != '543xvl-kit-1' or manifest['revision'] != '007':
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
        verify_population(z,manifest)
        return manifest


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('zip');a=p.parse_args()
    verify(a.zip);print('PASS: every kit payload and manifest hash verified')
