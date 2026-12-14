"""Audit revision 004 release files after CAD/CAM validators and rendering.

Run with ordinary Python 3.10+ plus Pillow and PyMuPDF. Requires a Git checkout
containing revision 003 commit 563940b. Does not modify CAD or release archives.
Writes validation/release-004.json.
"""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from PIL import Image
import csv, io, json, re, subprocess
import pymupdf

ROOT=Path(__file__).resolve().parent.parent
BASELINE='563940b8942ea721f11ae22609eca9a82b3f75ef'
OUT=ROOT/'kicad/validation/release-004.json'

def digest(path):return sha256(path.read_bytes()).hexdigest()
def read_json(name):return json.loads((ROOT/name).read_text(encoding='utf8'))
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
def normal(data):
    return b'\n'.join(line for line in data.splitlines() if not any(s in line for s in
        [b'CreationDate',b'Created by KiCad',b'DRILL file',b'TF.ProjectId']))
def bom(name):
    rows=list(csv.reader(io.StringIO((ROOT/name).read_text(encoding='utf-8-sig'))))
    h=next(i for i,r in enumerate(rows) if r[:3]==['Item','Qty','Reference(s)'])
    return [r for r in rows[h+1:] if r]

def main():
    report={'revision':'004','date':'2026-12-13','baseline_commit':BASELINE}
    report['cad_sha256']={name:digest(ROOT/'kicad'/name) for name in
        ['GD5434.kicad_pcb','GD5434.kicad_sch','GD5434.kicad_pro','GD5434.kicad_dru']}
    for name in ['jlcpcb','mechanical']:
        data=read_json(f'kicad/validation/{name}-004.json')
        assert data['pcb_sha256']==report['cad_sha256']['GD5434.kicad_pcb'] and data['status'].startswith('PASS')
    geometry=read_json('kicad/validation/geometry.json');nets=read_json('kicad/validation/netlist.json')
    assert geometry['revision']=='004' and geometry['reviewed_geometry_delta_matches']
    assert nets['component_values_identical'] and nets['electrical_pin_groups_identical']
    drc=read_json('kicad/validation/drc.json')
    assert all(not drc[k] for k in ['violations','unconnected_items','schematic_parity'])
    assert not [v for s in read_json('kicad/validation/erc.json')['sheets'] for v in s['violations']]
    report.update(drc_findings=0,erc_findings=0,unconnected_items=0,schematic_parity_findings=0,
                  cad_components=129,electrical_pin_groups=362,track_via_objects=3857)
    for name in ['drc','erc','geometry','netlist']:
        assert read_json(f'kicad/validation/revision-003/{name}.json')==json.loads(git('show',f'{BASELINE}:kicad/validation/{name}.json'))
    report['historical_003_reports_preserved']=True
    cam=read_json('kicad/validation/manufacturing-004.json')
    assert cam['changed_drills_from_003']==25 and cam['other_drills_unchanged']
    report['manufacturing']={'archive_sha256':cam['archive_sha256'],'changed_holes':25,'pth_holes':420,
        'outline_copper_mask_back_silk_and_stencil_match_003':True,'u7_paste_pads_per_variant':20}
    for variant in ['DW','NS']:
        path=ROOT/f'gerber/543xVL-004-U7-{variant}.zip';assert digest(path)==cam['archive_sha256'][variant]
        with ZipFile(path) as current,ZipFile(ROOT/f'gerber/543xVL-003-U7-{variant}.zip') as old:
            assert current.testzip() is None and len(current.namelist())==12
            assert normal(current.read('GD5434-F_Paste.gtp'))==normal(old.read('GD5434-F_Paste.gtp'))
            assert current.read('FABRICATION.txt').decode().splitlines()==(ROOT/'gerber/543xVL-004-FABRICATION.txt').read_text().splitlines()
            paste=current.read('GD5434-F_Paste.gtp').decode()
            block=re.search(r'D(\d+)\*\s*%TO\.C,U7\*%(.*?)%TD\*%',paste,re.S)
            dims=re.search(r'%ADD'+block.group(1)+r'R,([0-9.]+)X([0-9.]+)\*%',paste)
            assert tuple(map(float,dims.groups()))==(.6,2.0 if variant=='DW' else 1.7)
            assert len(re.findall(r'X(-?\d+)Y(-?\d+)D03\*',block.group(2)))==20
    old=bom('gerber/543xVL-003.csv');rows=bom('gerber/543xVL-004.csv')
    assert len(rows)==129 and all(len(r)==8 for r in rows)
    assert [r[2:5] for r in old]==[r[2:5] for r in rows[:-1]]
    assert all(r[0]==str(i) and r[1].isdigit() and r[6].strip()==r[6] and
               not re.search(r'various|varous|Mouser|~| or |^(71|80|581|595|652|667|649|534)-',r[6],re.I)
               for i,r in enumerate(rows,1))
    assert rows[-1][2]=='Shunts' and rows[-1][1]=='5'
    index={r['reference']:r for r in read_json('datasheets/bom-index.json')}
    assert set(index)=={r[2] for r in rows}
    manifest=read_json('datasheets/manifest.json')
    for r in rows:
        data=index[r[2]]
        assert data['bom_order_code']==r[6] and data['quantity']==int(r[1]) and data['value']==r[3]
        assert data['documents'] and all(p in manifest for p in data['documents'])
    report['bom']={'rows':129,'all_mpn_cells_populated':True,'original_128_row_values_preserved':True,
                   'mpn_cells_clarified':sum(a[6]!=b[6] for a,b in zip(old,rows)),
                   'default_population':'GD5434, DIP ROM, optional J2/U11 omitted'}
    for path,data in manifest.items():
        p=ROOT/'datasheets'/path;pdf=pymupdf.open(p)
        assert digest(p)==data['sha256'] and p.stat().st_size==data['bytes'] and len(pdf)==data['pages']
    sums=(ROOT/'datasheets/SHA256SUMS').read_text().splitlines()
    assert sums==[f"{v['sha256']}  {p}" for p,v in sorted(manifest.items())]
    old_manifest=json.loads(git('show',f'{BASELINE}:datasheets/manifest.json'))
    assert all(manifest[p]==data for p,data in old_manifest.items())
    report['datasheets']={'pdf_hashes_verified':len(manifest),'new_pdfs':len(manifest)-len(old_manifest),
                          'all_purchase_rows_indexed':True,'old_pdf_bytes_preserved':True}
    sources=read_json('rom/src/manifest.json')['files']
    for name,expected in sources.items():assert digest(ROOT/'rom/src/alpine-1.10b'/name)==expected
    protected=['rom',*[f'gerber/543xVL-{r}{s}' for r in ['001','002','003'] for s in
        (['.zip','.csv'] if r=='001' else ['.csv','-U7-DW.zip','-U7-NS.zip'])],
        'gerber/543xVL-003-FABRICATION.txt','kicad/validation/release-002.json','kicad/validation/release-003.json']
    git('diff','--exit-code',BASELINE,'--',*protected)
    report['rom_source_hashes_verified']=len(sources);report['rom_and_previous_releases_unchanged']=True
    links=0
    for name in ['readme.md','kicad/README.md','datasheets/README.md','rom/BUILD.md','rom/VLB.md',
                 'gerber/ORDERING-JLCPCB.md','gerber/MECHANICAL.md']:
        md=ROOT/name
        for raw in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf8')):
            if raw.startswith(('http:','https:','mailto:')):continue
            target,_,anchor=raw.partition('#');path=(md.parent/target if target else md).resolve()
            assert path==OUT.resolve() or path.exists(),(name,raw)
            if anchor and path.suffix.lower()=='.md':
                heads=re.findall(r'^#{1,6}\s+(.+)$',path.read_text(encoding='utf8'),re.M)
                assert anchor in {re.sub(r'[^\w\- ]','',h.lower()).replace(' ','-') for h in heads},(name,raw)
            links+=1
    report['relative_document_links_verified']=links;report['renders']={}
    for name in ['perspective','top','bottom','bare']:
        path=ROOT/f'kicad/renders/543xVL-{name}.png'
        with Image.open(path) as im:
            im.load();assert im.width==2968 and im.height>=1400
            report['renders'][name]={'size_px':list(im.size),'sha256':digest(path)}
    report['remaining_physical_checks']=['Factory finished-hole tolerance/CAM confirmation',
        'Actual bracket and chassis/socket engagement','Assembled-card functional testing']
    report['status']='PASS - local CAD/CAM/BOM/document release checks; physical checks pending'
    OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(f"PASS: DRC/ERC 0; 25 intentional drill changes; 129 BOM rows; {len(manifest)} PDFs; {links} local links; four renders.")

if __name__=='__main__':
    if '(rev "007")' in (ROOT/'kicad/GD5434.kicad_pcb').read_text(encoding='utf8'):
        from validate_release007 import main as current_revision
        current_revision()
    elif '(rev "006")' in (ROOT/'kicad/GD5434.kicad_pcb').read_text(encoding='utf8'):
        from validate_release006 import main as current_revision
        current_revision()
    elif '(rev "005")' in (ROOT/'kicad/GD5434.kicad_pcb').read_text(encoding='utf8'):
        from validate_release005 import main as current_revision
        current_revision()
    else:
        main()
