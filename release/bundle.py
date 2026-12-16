"""Create a complete, hash-manifested revision 007 assembly kit from a selected configuration."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import posixpath
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'assembly'))
sys.path.insert(0, str(ROOT/'rom'))
sys.path.insert(0, str(ROOT/'testing'))
from generate import SPEC, generate, csv_text
from pack_flash import read_bank
from passport import blank
from stencil import stencil_files
from pcb_archive import verify as verify_pcb_archive
from placement import files as placement_files
from build_web import compile_editor


def json_bytes(data):
    return (json.dumps(data, indent=2, ensure_ascii=False)+'\n').encode('utf8')


def render_start(result, image):
    c=result['configuration']
    selector='JP4: closed=bank 0, open=bank 1' if c['dual_bios'] else 'No bank selector; Flash defaults to upper bank 1'
    values=dict(gpu_mpn=c['gpu_mpn'],rom=c['rom'],u7=c['u7'].upper(),boards=c['boards'],gerber=result['gerber'],
                dram_mpn=SPEC['dram_options'][c['dram']]['mpn'],dram_note=SPEC['dram_options'][c['dram']]['note'],
                r103='10 kohm' if c['rom']=='flash' else '0 ohm',selector=selector,r104='1 kohm fitted' if c['dual_bios'] else 'omitted',
                image_bytes=len(image),rom_sha256=sha256(image).hexdigest())
    text=(ROOT/'release/start-here.md').read_text(encoding='utf8')
    return re.sub(r'\{\{([a-z0-9_]+)\}\}',lambda m:str(values[m.group(1)]),text)


def verify_inputs():
    verify_pcb_archive()
    if (ROOT/'testing/passport.html').read_text(encoding='utf8')!=compile_editor():
        raise ValueError('Rebuild passport.html after editing its sources')
    sys.path.insert(0,str(ROOT/'mechanical'))
    from check import verify as verify_mechanical
    verify_mechanical()
    board = json.loads((ROOT/'assembly/board-data.json').read_text(encoding='utf8'))
    for path, digest in board['source_hashes'].items():
        if sha256((ROOT/path).read_bytes()).hexdigest() != digest:
            raise ValueError('Stale assembly geometry/BOM: '+path)
    html=(ROOT/'assembly/assembly.html').read_text(encoding='utf8')
    payload=re.search(r'<script id="assembly-data" type="application/json">(.*?)</script>',html,re.S).group(1)
    template=(ROOT/'assembly/template.html').read_text(encoding='utf8')
    compiled=template.replace('/*__ENGINE__*/',(ROOT/'assembly/engine.js').read_text(encoding='utf8')).replace('/*__APP__*/',(ROOT/'assembly/app.js').read_text(encoding='utf8')).replace('__DATA__',payload)
    if compiled!=html or {k:v for k,v in json.loads(payload).items() if k!='drawings'}!=board:
        raise ValueError('Rebuild assembly.html after changing the map sources')
    docs = json.loads((ROOT/'docs/print/manifest.json').read_text(encoding='utf8'))
    for path, digest in docs['sources'].items():
        if sha256((ROOT/path).read_bytes()).hexdigest() != digest:
            raise ValueError('Rebuild printable documents: '+path)
    for path, entry in docs['files'].items():
        if sha256((ROOT/'docs/print'/path).read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError('Printable document hash mismatch: '+path)
    cam = json.loads((ROOT/'kicad/validation/manufacturing-007.json').read_text())
    for variant, digest in cam['archive_sha256'].items():
        if sha256((ROOT/f'gerber/543xVL-007-U7-{variant}.zip').read_bytes()).hexdigest() != digest:
            raise ValueError('Gerber archive does not match reviewed CAM evidence')
    diag = json.loads((ROOT/'diagnostics/bin/build.json').read_text())
    if sha256((ROOT/'diagnostics/bin/DIAG543X.COM').read_bytes()).hexdigest() != diag['sha256'] or sha256((ROOT/'diagnostics/DIAG543X.ASM').read_bytes()).hexdigest() != diag['source_sha256']:
        raise ValueError('Diagnostic binary/source mismatch; rebuild')


def build(options, output, bank0=None, bank1=None):
    result = generate(options); c = result['configuration']
    if bank1 and not (c['rom'] == 'flash' and c['dual_bios']):
        raise ValueError('A separate bank 1 requires two-bank Flash')
    verify_inputs()
    first_path = bank0 or ROOT/'rom/rebuilt/alpine-1.10b-vlb.bin'
    first = read_bank(first_path); second = read_bank(bank1) if bank1 else first
    image = first+second if c['rom'] == 'flash' else first
    files = {}; doc_sources = {}
    def add(name, path):
        files[name] = Path(path).read_bytes()
        if Path(path).suffix=='.md':doc_sources[name]=Path(path).relative_to(ROOT).as_posix()
    files['purchase.csv'] = b'\xef\xbb\xbf'+csv_text(result, True).encode('utf8')
    files['population.csv'] = b'\xef\xbb\xbf'+csv_text(result).encode('utf8')
    files['configuration.json'] = json_bytes(result)
    for name,content in placement_files(result).items():files['manufacturing/placement/'+name]=content
    add('assembly/placement-data.json',ROOT/'assembly/placement-data.json')
    files['rom/program.bin'] = image
    files['rom/bank0.bin'] = first
    if c['rom'] == 'flash':
        files['rom/bank1.bin'] = second
    files['rom/image.json'] = json_bytes({'program_bytes': len(image), 'sha256': sha256(image).hexdigest(),
        'bank0_sha256': sha256(first).hexdigest(), 'bank1_sha256': sha256(second).hexdigest() if c['rom']=='flash' else None,
        'source': 'custom unqualified image' if bank0 else 'rebuilt Alpine 1.10B VL/ISA',
        'bank1_source': 'custom unqualified image' if bank1 else 'duplicate bank 0',
        'physical_hardware_tested': False, 'programming': 'External programmer, correct exact device profile, whole-device readback comparison.'})
    add('manufacturing/'+result['gerber'], ROOT/'gerber'/result['gerber'])
    for name,content in stencil_files(result).items():
        files['manufacturing/stencil/'+name]=content
    for path in ['ORDERING-JLCPCB.md', 'MECHANICAL.md', '543xVL-007-FABRICATION.txt']:
        add('manufacturing/'+path, ROOT/'gerber'/path)
    for file in (ROOT/'docs/print').glob('*-007.pdf'):
        add('documents/'+file.name, file)
    for path in ['DIAG543X.COM', 'build.json']:
        add('diagnostics/bin/'+path, ROOT/'diagnostics/bin'/path)
    add('diagnostics/report.py', ROOT/'diagnostics/report.py')
    add('diagnostics/README.md', ROOT/'diagnostics/README.md')
    add('rom/FLASH.md', ROOT/'rom/FLASH.md')
    for name in ['schematic.html','rom.html','troubleshooting.html','electrical.html','electrical.json','emulator.html','revision-diff.html','revision-diff.json','README.md','ELECTRICAL-006.md','DRAM-OPTIONS.md','TOOLS-1.7.md','registers.html','routing.html','simulations.html','cam-connectivity.html','tolerances.html','bootdisk.html','routing.json','simulations.json','cam-connectivity.json','TOOLS-1.8.md','memory-paths.html','memory-faults.html','bus-logic.html','placement.html','compare.html','memory-paths.json','bus-logic.json','bus-timing.html','rom-trace.html','mutations.html','diagnostic-coverage.html','bus-timing.json','rom-trace.json','mutations.json','TOOLS-1.9.md']:
        add('engineering/'+name,ROOT/'engineering'/name)
    add('manufacturing/543xVL-007.d356',ROOT/'gerber/543xVL-007.d356')
    for path in (ROOT/'engineering/simulation').glob('*.cir'):add('engineering/simulation/'+path.name,path)
    for name in ['diagnostics/bootdisk.py','diagnostics/BOOTDISK.md','diagnostics/DIAG543X.ASM','diagnostics/BLTEXT.ASM','diagnostics/BLTEXT.INC','diagnostics/BIOSCHK.ASM','diagnostics/blt_cases.py','diagnostics/bltext-cases.json','emulator/fat12.py','emulator/dependencies.json','mechanical/tolerances.json']:
        add(name,ROOT/name)
    add('LICENSE',ROOT/'LICENSE')
    for name in ['testing/passport.py','assembly/generate.py','assembly/variants.json']:
        add(name,ROOT/name)
    files['passport.json'] = json_bytes(blank('', c))
    files['passport.html'] = compile_editor(c).encode('utf8')
    for name in ['index.html','records.json','README.md']:
        add('compatibility/'+name,ROOT/'compatibility'/name)
    mechanical_files=list(json.loads((ROOT/'mechanical/manifest.json').read_text())['files'])+['manifest.json','README.md','reference/keystone-brackets-cutouts.pdf']
    for name in mechanical_files:
        add('mechanical/'+name,ROOT/'mechanical'/name)
    selected_docs = sorted({name for row in result['rows'] if row['qty'] for name in row['documents']})
    for name in selected_docs:
        add('datasheets/'+name, ROOT/'datasheets'/name)
    # Keep the complete archived reference set, including documents not directly
    # indexed by a fitted BOM row, and preserve offline alternate/DNP links.
    all_docs = {name for row in result['rows'] for name in row['documents']}
    all_docs.update(name for option in SPEC['dram_options'].values() for name in option['documents'])
    all_docs.update(json.loads((ROOT/'datasheets/manifest.json').read_text(encoding='utf8')))
    for name in sorted(all_docs):
        add('datasheets/'+name, ROOT/'datasheets'/name)
    html = (ROOT/'assembly/assembly.html').read_text(encoding='utf8')
    pattern = r'(<script id="assembly-data" type="application/json">)(.*?)(</script>)'
    match = re.search(pattern, html, re.S)
    embedded = json.loads(match.group(2)); embedded['bundle_configuration'] = c
    payload = json.dumps(embedded, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    html = html[:match.start(2)] + payload + html[match.end(2):]
    html = html.replace('https://github.com/adsdevdoo/543xVL/blob/main/datasheets/', 'datasheets/')
    files['assembly.html'] = html.encode('utf8')
    files['START-HERE.md'] = render_start(result, image).encode('utf8')
    for name,source in doc_sources.items():
        def link(match):
            target=match.group(1)
            if target.startswith(('http:','https:','mailto:','#')):return match.group(0)
            file=target.split('#',1)[0]
            local=posixpath.normpath(posixpath.join(posixpath.dirname(name),file))
            if local in files:return match.group(0)
            remote=posixpath.normpath(posixpath.join(posixpath.dirname(source),target))
            return '](https://github.com/adsdevdoo/543xVL/blob/main/'+remote+')'
        files[name]=re.sub(r'\]\(([^)]+)\)',link,files[name].decode('utf8')).encode('utf8')
    try:
        commit = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
        dirty = bool(subprocess.check_output(['git', '-C', str(ROOT), 'status', '--porcelain']))
    except (OSError, subprocess.CalledProcessError):
        commit, dirty = None, None
    manifest = {'format': '543xvl-kit-1', 'revision': '007', 'configuration': c, 'source_commit': commit,
        'source_worktree_dirty': dirty, 'source_hashes': embedded['source_hashes'],
        'files': {name: {'sha256': sha256(content).hexdigest(), 'bytes': len(content)} for name, content in sorted(files.items())}}
    files['MANIFEST.json'] = json_bytes(manifest)
    files['SHA256SUMS'] = ''.join(sha256(content).hexdigest()+'  '+name+'\n' for name, content in sorted(files.items())).encode('utf8')
    output = Path(output); output.parent.mkdir(parents=True, exist_ok=True)
    # Fixed ZIP metadata makes the same inputs byte-reproducible.
    temporary = output.with_name(output.name+'.tmp')
    with ZipFile(temporary, 'w', ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in sorted(files.items()):
            info = ZipInfo(name, (2026, 12, 13, 0, 0, 0)); info.compress_type=ZIP_DEFLATED; info.external_attr=0o100744 << 16
            archive.writestr(info, content)
    temporary.replace(output)
    return manifest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config', type=Path, help='Exported configuration.json (or plain option object)')
    for key, choices in SPEC['choices'].items():
        p.add_argument('--'+key.replace('_','-'), choices=choices)
    p.add_argument('--gpu-mpn'); p.add_argument('--boards', type=int)
    for key in ['socket','dual_bios','feature','eeprom','led']:
        p.add_argument('--'+key.replace('_','-'), action=argparse.BooleanOptionalAction)
    p.add_argument('--bank0', type=Path); p.add_argument('--bank1', type=Path)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    try:
        raw = json.loads(a.config.read_text(encoding='utf8')) if a.config else {}
        options = raw.get('configuration', raw)
        overrides = {k: v for k, v in vars(a).items() if k in SPEC['defaults'] and v is not None}
        manifest = build(options | overrides, a.output, a.bank0, a.bank1)
        print(f'{a.output}: {len(manifest["files"])} payload files')
    except (ValueError, OSError, KeyError) as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
