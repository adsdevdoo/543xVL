"""Filter native KiCad paste plots by the selected population (gerbonara 1.6.3)."""
from collections import Counter
from hashlib import sha256
import argparse
import json
from pathlib import Path
import sys
from zipfile import ZipFile
from gerbonara import GerberFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'assembly'))
from generate import generate


def stencil_files(result):
    active = {r['ref'] for r in result['rows'] if r['qty'] and r['ref']}
    known = {r['ref'] for r in result['rows'] if r['ref']}
    source = ROOT/'gerber'/f'543xVL-007-U7-{result["configuration"]["u7"].upper()}.zip'
    report = {'format': '543xvl-stencil-1', 'configuration': result['configuration'],
              'source_archive_sha256': sha256(source.read_bytes()).hexdigest(), 'sides': {}}
    files = {}
    with ZipFile(source) as archive:
        files['GD5434-Edge_Cuts.gm1'] = archive.read('GD5434-Edge_Cuts.gm1')
        for side, suffix in [('F','gtp'), ('B','gbp')]:
            name = f'GD5434-{side}_Paste.{suffix}'
            plot = GerberFile.from_string(archive.read(name).decode('utf8'))
            counts = Counter()
            kept = []
            for obj in plot.objects:
                ref = obj.attrs.get('.C', ())
                if len(ref) != 1 or ref[0] not in known:
                    raise ValueError('Unidentified paste object; refusing to guess its population: '+repr(ref))
                if ref[0] in active:
                    kept.append(obj); counts[ref[0]] += 1
            omitted = len(plot.objects)-len(kept)
            plot.objects = kept
            # Native apertures and coordinates are retained, including the U7
            # package-specific geometry. No pad-size reduction is invented here.
            content = plot.write_to_bytes()
            parsed = GerberFile.from_string(content.decode('utf8'))
            if len(parsed.objects) != len(kept):
                raise ValueError('Paste round-trip lost objects')
            files[name] = content
            report['sides'][side] = {'objects': len(kept), 'omitted_objects': omitted,
                'references': dict(sorted(counts.items())), 'sha256': sha256(content).hexdigest()}
    files['stencil.json'] = (json.dumps(report, indent=2)+'\n').encode()
    files['README.txt'] = (
        'MK-543xVL-007 configuration-specific stencil\n'
        'Use these F.Paste/B.Paste files for the selected assembly. The universal PCB ZIP has no paste layers.\n'
        'Copper, mask, drill and the PCB order archive are unchanged.\n'
        'DNP and the unselected U7/ROM/selector alternatives are excluded.\n'
        'The outline is for alignment; bottom paste uses original PCB coordinates (not a mirrored drawing).\n'
        'Through-hole parts without native paste apertures remain hand soldered.\n'
        'This defines apertures only: agree stencil thickness/frame with the assembler.\n'
        'Check stencil.json and population.csv before manufacture; regenerate after configuration changes.\n'
    ).encode()
    return files


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args(); raw=json.loads(a.config.read_text(encoding='utf-8-sig'))
    files=stencil_files(generate(raw.get('configuration',raw)))
    a.output.mkdir(parents=True,exist_ok=True)
    for name,content in files.items():(a.output/name).write_bytes(content)
    print('Configuration-specific stencil:',a.output)


if __name__=='__main__':main()
