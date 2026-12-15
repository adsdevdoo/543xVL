"""Audit the 007 CAD/CAM/BOM/software/document release after exports and tests.

Python 3.10+, Pillow, PyMuPDF and Node.js. Requires baseline 006 commit in Git.
Does not change CAD, ROM images or manufacturing archives.
"""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import csv,io,json,re,subprocess,sys
from PIL import Image
import pymupdf

ROOT=Path(__file__).resolve().parent.parent
BASE='89627fea8d4328da19e83669d5d7555d83299fb0'
OUT=ROOT/'kicad/validation/release-007.json'
def digest(path):return sha256(path.read_bytes()).hexdigest()
def data(path):return json.loads((ROOT/path).read_text(encoding='utf8'))
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
def bom(path):
    rows=list(csv.reader(io.StringIO((ROOT/path).read_text(encoding='utf-8-sig'))))
    start=next(i for i,r in enumerate(rows) if r[:3]==['Item','Qty','Reference(s)'])
    return [r for r in rows[start+1:] if r]

def main():
    cad={name:digest(ROOT/'kicad'/name) for name in ['GD5434.kicad_pcb','GD5434.kicad_sch','GD5434.kicad_pro','GD5434.kicad_dru']}
    report={'revision':'007','date':'2026-12-14','baseline_commit':BASE,'cad_sha256':cad}
    for name in ['revision-007-changes','jlcpcb-007','mechanical-007','models-007']:
        r=data(f'kicad/validation/{name}.json');assert r['pcb_sha256']==cad['GD5434.kicad_pcb'] and r['status'].startswith('PASS'),name
    geometry=data('kicad/validation/geometry.json');nets=data('kicad/validation/netlist.json')
    assert geometry['cad_components']==142 and geometry['track_via_objects']==3882 and geometry['reviewed_geometry_delta_matches']
    assert geometry['only_expected_cad_changes'] and geometry['remaining_components_and_routing_unchanged'] and geometry['zone_boundaries_and_settings_unchanged']
    assert nets['schematic_board_pin_groups_match'] and nets['electrical_pin_groups']==365
    assert nets['only_SW1_endpoints_removed_from_006']
    drc=data('kicad/validation/drc.json');assert all(not drc[k] for k in ['violations','unconnected_items','schematic_parity'])
    assert not [v for s in data('kicad/validation/erc.json')['sheets'] for v in s['violations']]
    report['cad_checks']={'drc':0,'erc':0,'unconnected':0,'parity':0,'old_components_preserved':142,'added_footprints':0,'pin_groups':365,'tracks_vias':3882}
    for name in ['drc','erc','geometry','netlist']:
        assert data(f'kicad/validation/revision-006/{name}.json')==json.loads(git('show',f'{BASE}:kicad/validation/{name}.json'))
    cam=data('kicad/validation/manufacturing-007.json')
    assert cam['pth_holes']==425 and cam['npth_holes']==0 and cam['all_420_old_drills_preserved']
    for variant in ['DW','NS']:
        path=ROOT/f'gerber/543xVL-007-U7-{variant}.zip';assert digest(path)==cam['archive_sha256'][variant]
        with ZipFile(path) as z:
            assert z.testzip() is None and len(z.namelist())==13 and 'GD5434-B_Paste.gbp' in z.namelist()
            assert z.read('FABRICATION.txt').decode().splitlines()==(ROOT/'gerber/543xVL-007-FABRICATION.txt').read_text().splitlines()
            paste=z.read('GD5434-F_Paste.gtp').decode()
            block=re.search(r'D(\d+)\*\s*%TO\.C,U7\*%(.*?)%TD\*%',paste,re.S);assert block
            dims=re.search(r'%ADD'+block.group(1)+r'R,([0-9.]+)X([0-9.]+)\*%',paste);assert dims
            assert tuple(map(float,dims.groups()))==(.6,2.0 if variant=='DW' else 1.7)
            assert len(re.findall(r'X(-?\d+)Y(-?\d+)D03\*',block.group(2)))==20
    report['manufacturing']={k:cam[k] for k in ['archive_sha256','pth_holes','npth_holes','all_420_old_drills_preserved','backside_testpoint_mask_openings_verified']}
    rows=bom('gerber/543xVL-007.csv');old=bom('gerber/543xVL-006.csv')
    assert len(rows)==135 and len(old)==136
    previous={r[2]:r for r in old};assert {r[2] for r in rows}==set(previous)-{'SW1'}
    for i,r in enumerate(rows,1):
        a=previous[r[2]];assert len(r)==8 and r[0]==str(i) and r[1].isdigit() and r[6].strip()
        assert a[1:5]==r[1:5] and a[6]==r[6],r[2]
        assert a[5].replace('PCB 006','PCB 007')==r[5]
    manifest=data('datasheets/manifest.json');index={r['reference']:r for r in data('datasheets/bom-index.json')}
    assert len(manifest)==49 and set(index)=={r[2] for r in rows}
    for r in rows:
        entry=index[r[2]];assert entry['quantity']==int(r[1]) and entry['value']==r[3] and entry['bom_order_code']==r[6]
        assert entry['documents'] and all(p in manifest for p in entry['documents'])
    for name,entry in manifest.items():
        path=ROOT/'datasheets'/name
        with pymupdf.open(path) as pdf:assert len(pdf)==entry['pages']
        assert digest(path)==entry['sha256'] and path.stat().st_size==entry['bytes']
    assert (ROOT/'datasheets/SHA256SUMS').read_text().splitlines()==[f"{v['sha256']}  {p}" for p,v in sorted(manifest.items())]
    previous=json.loads(git('show',f'{BASE}:datasheets/manifest.json'))
    assert all(manifest[p]==v for p,v in previous.items())
    report['bom']={'purchase_rows':135,'only_SW1_removed_other_values_mpns_preserved':True,'all_positions_indexed':True,'pdfs_verified':48,'new_pdfs':0,'dram_alternative':'V53C16256SHK50 (preliminary candidate)'}
    sources=data('rom/src/manifest.json')['files']
    for name,expected in sources.items():assert digest(ROOT/'rom/src/alpine-1.10b'/name)==expected
    # Preserve baseline code, images, build evidence and archives. VLB.md is
    # living documentation: tooling 1.3 adds the new emulator results there.
    oldrom=git('ls-tree','-r','--name-only',BASE,'--','rom').decode().splitlines()
    protected=[p for p in oldrom if p not in ['rom/VLB.md','rom/FLASH.md','rom/build_rom.py']]+[f'gerber/543xVL-{r}{suffix}' for r in ['001','002','003','004','005','006'] for suffix in
        (['.zip','.csv'] if r=='001' else ['.csv','-U7-DW.zip','-U7-NS.zip'])]
    git('diff','--exit-code',BASE,'--',*protected)
    report['original_rom_source_files_verified']=len(sources);report['original_rom_sources_images_evidence_and_previous_archives_unchanged']=True
    report['allowed_rom_documentation_updates']=['rom/VLB.md','rom/FLASH.md']
    report['allowed_rom_build_tool_updates']=['rom/build_rom.py: exports hash-bound original LINK source map']
    bank=(ROOT/'rom/rebuilt/alpine-1.10b-vlb.bin').read_bytes();flash=(ROOT/'rom/rebuilt/alpine-1.10b-vlb-dual.bin').read_bytes()
    assert len(bank)==32768 and bank[:3]==bytes.fromhex('55 AA 40') and sum(bank)%256==0 and flash==bank*2
    flashmeta=data('rom/rebuilt/alpine-1.10b-vlb-dual.json');assert sha256(flash).hexdigest()==flashmeta['sha256']
    diag=data('diagnostics/bin/build.json')
    assert digest(ROOT/'diagnostics/bin/DIAG543X.COM')==diag['sha256'] and digest(ROOT/'diagnostics/DIAG543X.ASM')==diag['source_sha256']
    for name in ['BLTEXT.ASM','BLTEXT.INC','BIOSCHK.ASM']:
        assert digest(ROOT/'diagnostics'/name)==diag['include_sha256'][name]
    assert (ROOT/'diagnostics/bin/DIAG543X.COM').stat().st_size==diag['size'] and diag['emulator_tests']['dos_return_codes_verified']==[0,1,2,3,4,5]
    assert diag['physical_hardware_tested'] is False
    report['rom_flash']={'sha256':flashmeta['sha256'],'identical_32k_banks':True}
    report['dos_diagnostic']={'sha256':diag['sha256'],'size':diag['size'],'emulator_tests':diag['emulator_tests'],'physical_hardware_tested':False}
    board=data('assembly/board-data.json');assert len(board['parts'])==135 and len(board['footprints'])==142
    for path,expected in board['source_hashes'].items():assert digest(ROOT/path)==expected,path
    html=(ROOT/'assembly/assembly.html').read_text(encoding='utf8')
    embedded=re.search(r'<script id="assembly-data" type="application/json">(.*?)</script>',html,re.S).group(1)
    compiled=json.loads(embedded);assert {k:v for k,v in compiled.items() if k!='drawings'}==board
    template=(ROOT/'assembly/template.html').read_text(encoding='utf8')
    expected=template.replace('/*__ENGINE__*/',(ROOT/'assembly/engine.js').read_text(encoding='utf8')).replace('/*__APP__*/',(ROOT/'assembly/app.js').read_text(encoding='utf8')).replace('__DATA__',embedded)
    assert html==expected,'Rebuild assembly.html after editing its scripts/template'
    browser=data('assembly/browser-check.json');assert browser['status']=='PASS'
    assert browser['html_sha256']==digest(ROOT/'assembly/assembly.html') and browser['test_sha256']==digest(ROOT/'assembly/test_browser.cjs')
    for test in ['assembly/test_variants.py','rom/test_pack_flash.py']:
        run=subprocess.run([sys.executable,str(ROOT/test)],cwd=ROOT,text=True,encoding='utf8',capture_output=True)
        assert run.returncode==0,run.stdout+run.stderr
    report['assembly']={'python_js_combinations':1152,'valid':576,'rejected':576,'browser_checks':browser['checks'],'source_hashes':board['source_hashes']}
    links=0
    docs=['readme.md','kicad/README.md','kicad/SERVICE.md','datasheets/README.md','rom/BUILD.md','rom/VLB.md',
          'rom/FLASH.md','assembly/README.md','diagnostics/README.md','gerber/ORDERING-JLCPCB.md','gerber/MECHANICAL.md',
          'docs/README.md','testing/README.md','release/README.md','mechanical/README.md','compatibility/README.md','web/README.md',
          'engineering/README.md','engineering/DRAM-OPTIONS.md','engineering/ELECTRICAL-006.md','emulator/README.md']
    for name in docs:
        md=ROOT/name
        for raw in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf8')):
            if raw.startswith(('http:','https:','mailto:')):continue
            target,_,anchor=raw.partition('#');path=(md.parent/target if target else md).resolve()
            assert path==OUT.resolve() or path.exists(),(name,raw)
            if anchor and path.suffix.lower()=='.md':
                heads=re.findall(r'^#{1,6}\s+(.+)$',path.read_text(encoding='utf8'),re.M)
                assert anchor in {re.sub(r'[^\w\- ]','',h.lower()).replace(' ','-') for h in heads},(name,raw)
            links+=1
    documents=data('docs/print/manifest.json')
    for name,expected in documents['sources'].items():assert digest(ROOT/name)==expected,('stale PDF source',name)
    for name,entry in documents['files'].items():
        path=ROOT/'docs/print'/name;assert digest(path)==entry['sha256']
        with pymupdf.open(path) as pdf:assert len(pdf)==entry['pages']
    report['printable_documents']=documents['files']
    assert board['nets'] and all(p['net'] in board['nets'] for f in board['footprints'].values() for p in f['pads'] if p['net'])
    report['assembly']['nets']=len(board['nets'])
    report['relative_document_links_verified']=links;report['renders']={}
    for name in ['perspective','top','bottom','bare','jumper-bios']:
        path=ROOT/f'kicad/renders/543xVL-{name}.png'
        with Image.open(path) as im:
            im.load();assert im.width==2968 and im.height>=1400
            report['renders'][name]={'size_px':list(im.size),'sha256':digest(path)}
    electrical=data('engineering/electrical.json')
    for name,expected in electrical['source_sha256'].items():assert digest(ROOT/name)==expected,('stale electrical source',name)
    assert electrical['status']=='REVIEW_REQUIRED' and not electrical['physical_hardware_tested']
    report['electrical_qualification']={'status':electrical['status'],'open_items':electrical['open_items']}
    report['remaining_physical_checks']=['Verify MID external loading/rise times, GPU/DRAM noise/timing margins, and local VDD range/ripple',
        'Factory finished-hole tolerance/CAM confirmation','Actual bracket/chassis and selector access',
        'Assembled-card operation, both BIOS banks, rebuilt VLB BIOS and DOS utility on Cirrus hardware']
    report['status']='PASS - local CAD/CAM/BOM/software/document checks; electrical REVIEW_REQUIRED; physical qualification pending'
    OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
    print(f'PASS: DRC/ERC 0; 135 BOM rows; 49 PDFs; 1152 population cases; ROM packer/DOS evidence; {links} local links; five renders.')

if __name__=='__main__':main()
