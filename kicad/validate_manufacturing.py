"""Independently parse the revision 005 Gerber/Excellon release archives.

Run with Python 3.10+ and gerbonara 1.6.3 (pip install gerbonara==1.6.3).
Does not modify CAD or archives; writes validation/manufacturing-005.json.
"""
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile
from gerbonara import GerberFile, ExcellonFile
from gerbonara.utils import MM

ROOT=Path(__file__).resolve().parent


def normal(data, revision=False):
    ignored=[b'CreationDate',b'Created by KiCad',b'DRILL file']
    if revision:ignored.append(b'TF.ProjectId')
    return b'\n'.join(l for l in data.splitlines() if not any(s in l for s in ignored))


def outline_signature(data):
    """Compare actual plotted primitives, independent of KiCad version and EOLs."""
    primitives=[]
    for obj in GerberFile.from_string(data.decode('utf8')).objects:
        for primitive in obj.to_primitives(unit=MM):
            fields=asdict(primitive)
            for key,value in fields.items():
                if isinstance(value,float):fields[key]=round(value,6)
            # Direction has no meaning for a stroked line. Arc direction remains
            # in the signature, together with its endpoints and centre.
            if primitive.__class__.__name__=='Line' and (fields['x1'],fields['y1'])>(fields['x2'],fields['y2']):
                fields['x1'],fields['y1'],fields['x2'],fields['y2']=fields['x2'],fields['y2'],fields['x1'],fields['y1']
            primitives.append((primitive.__class__.__name__,json.dumps(fields,sort_keys=True)))
    return Counter(primitives)


def main():
    archives={name:ROOT.parent/'gerber'/f'543xVL-005-U7-{name}.zip' for name in ['DW','NS']}
    contents={}
    for name,path in archives.items():
        with ZipFile(path) as z:
            assert z.testzip() is None
            contents[name]={n:z.read(n) for n in z.namelist()}
        assert len(contents[name])==13
        # Git may check the text file out with CRLF on Windows; line endings
        # do not change the fabrication instructions stored in the ZIP.
        assert contents[name]['FABRICATION.txt'].decode('utf-8').splitlines()==(
            ROOT.parent/'gerber/543xVL-005-FABRICATION.txt').read_text(encoding='utf-8').splitlines()
    a,b=contents['DW'],contents['NS']
    assert a.keys()==b.keys()
    differences=sorted(n for n in a if normal(a[n])!=normal(b[n]))
    assert differences==['ASSEMBLY.txt','GD5434-F_Paste.gtp']
    with ZipFile(ROOT.parent/'gerber/543xVL-004-U7-DW.zip') as old:
        previous_drills=old.read('GD5434-PTH.drl')
        assert outline_signature(a['GD5434-Edge_Cuts.gm1'])==outline_signature(old.read('GD5434-Edge_Cuts.gm1')),'Plotted outline geometry differs from 004'
    report={'revision':'005','date':'2026-12-13','members_per_zip':13,
            'archive_sha256':{k:sha256(v.read_bytes()).hexdigest() for k,v in archives.items()},
            'variant_differences':differences,'outline_matches_004':True,
            'copper_setback_mm':{},'mask_windows_per_side':3}
    with tempfile.TemporaryDirectory(prefix='543xvl-cam-') as tmp:
        tmp=Path(tmp)
        for n,data in a.items():
            assert Path(n).name==n
            (tmp/n).write_bytes(data)
        gerbers={p.name:GerberFile.open(p) for p in tmp.iterdir() if p.suffix not in ['.txt','.drl']}
        assert len(gerbers)==9
        for side,ext in [('F','gts'),('B','gbs')]:
            mask=gerbers[f'GD5434-{side}_Mask.{ext}']
            assert all(o.polarity_dark for o in mask.objects)
            for bounds in [((164.59,-132),(245.83,-124.05)),
                           ((27.68,-131.6),(42.23,-124.5)),
                           ((44.13,-131.6),(101.86,-124.5))]:
                matches=[o for o in mask.objects if o.bounding_box()==bounds]
                assert len(matches)==1,(side,bounds)
                o=matches[0]
                assert not any(o.arc_centers)
                (x1,y1),(x2,y2)=bounds
                assert {(x1,y1),(x1,y2),(x2,y1),(x2,y2)}.issubset(o.outline)
                area=abs(sum(ax*by-bx*ay for (ax,ay),(bx,by) in
                             zip(o.outline,o.outline[1:]+o.outline[:1])))/2
                assert abs(area-(x2-x1)*(y2-y1))<1e-6
        for side,ext in [('F','gtl'),('B','gbl')]:
            cu=gerbers[f'GD5434-{side}_Cu.{ext}']
            boxes=[o.bounding_box() for o in cu.objects]
            for name,x1,x2,edge,wanted in [('ISA',164.592,245.8085,131.953,1.25),
                                         ('VLB',27.686,101.854,131.572,1.652)]:
                lower=min(bb[0][1] for bb in boxes if bb[0][0]<=x2 and bb[1][0]>=x1)
                setback=round(edge+lower,6)
                assert setback>=wanted-1e-6,(side,name,setback)
                report['copper_setback_mm'][f'{side}_{name}']=setback
        plated=ExcellonFile.open(tmp/'GD5434-PTH.drl')
        nonplated=ExcellonFile.open(tmp/'GD5434-NPTH.drl')
        (tmp/'previous-PTH.drl').write_bytes(previous_drills)
        previous=ExcellonFile.open(tmp/'previous-PTH.drl')
        def holes(drill):
            return Counter((round(o.x,6),round(o.y,6),round(o.tool.diameter,6)) for o in drill.objects)
        old_holes,new_holes=holes(previous),holes(plated)
        expected=Counter({(247.0,-59.0,.3):1,(255.0,-59.0,.3):1,(214.8,-69.5,.3):1,(216.0,-70.5,.3):1,
                          (225.0,-74.9,1.02):1,(225.0,-77.44,1.02):1})
        assert not old_holes-new_holes and new_holes-old_holes==expected
        assert holes(nonplated)==Counter({(212.6,-75.0,.9):1,(219.4,-75.0,.9):1})
        report['new_vias_from_004']=4;report['jp4_header_holes_added']=2;report['all_420_old_drills_preserved']=True
        assert len(plated.objects)==426 and len(nonplated.objects)==2
        assert min(o.tool.diameter for o in plated.objects)==.3
        report['pth_holes']=426;report['npth_holes']=2
        report['drill_diameters_mm']=dict(sorted(Counter(o.tool.diameter for o in plated.objects).items()))
        # 0.8 mm lands plus the PCB setup's 0.0508 mm mask expansion.
        # KiCad tessellates mask circles; allow up to 0.01 mm polygon error.
        tps=[(235.204,-101.1405),(239,-101.14),(106.68,-100.076),(134.366,-99.822),
             (134.366,-98.298),(74.93,-100.076),(132,-94.5),(72.8,-100.076)]
        maskboxes=[o.bounding_box() for o in gerbers['GD5434-B_Mask.gbs'].objects]
        for x,y in tps:
            expectedbox=((x-.4508,y-.4508),(x+.4508,y+.4508))
            assert any(all(abs(a-b)<.01 for aa,bb in zip(box,expectedbox) for a,b in zip(aa,bb)) for box in maskboxes),(x,y)
        report['backside_testpoint_mask_openings_verified']=8
        assert len(gerbers['GD5434-B_Paste.gbp'].objects)>=2
    report['status']='PASS - independent CAM parsing, not factory acceptance'
    (ROOT/'validation/manufacturing-005.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('PASS: both 005 archives, six continuous mask windows, four copper setbacks, outline, eight TP mask openings and 426 PTH + 2 NPTH holes')


if __name__=='__main__':
    main()
