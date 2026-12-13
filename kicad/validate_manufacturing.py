"""Independently parse the revision 003 Gerber/Excellon release archives.

Run with Python 3.10+ and gerbonara 1.6.3 (pip install gerbonara==1.6.3).
Does not modify CAD or archives; writes validation/manufacturing-003.json.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile
from gerbonara import GerberFile, ExcellonFile

ROOT=Path(__file__).resolve().parent


def normal(data, revision=False):
    ignored=[b'CreationDate',b'Created by KiCad',b'DRILL file']
    if revision:ignored.append(b'TF.ProjectId')
    return b'\n'.join(l for l in data.splitlines() if not any(s in l for s in ignored))


def main():
    archives={name:ROOT.parent/'gerber'/f'543xVL-003-U7-{name}.zip' for name in ['DW','NS']}
    contents={}
    for name,path in archives.items():
        with ZipFile(path) as z:
            assert z.testzip() is None
            contents[name]={n:z.read(n) for n in z.namelist()}
        assert len(contents[name])==12
        # Git may check the text file out with CRLF on Windows; line endings
        # do not change the fabrication instructions stored in the ZIP.
        assert contents[name]['FABRICATION.txt'].decode('utf-8').splitlines()==(
            ROOT.parent/'gerber/543xVL-003-FABRICATION.txt').read_text(encoding='utf-8').splitlines()
    a,b=contents['DW'],contents['NS']
    assert a.keys()==b.keys()
    differences=sorted(n for n in a if normal(a[n])!=normal(b[n]))
    assert differences==['ASSEMBLY.txt','GD5434-F_Paste.gtp']
    with ZipFile(ROOT.parent/'gerber/543xVL-002-U7-DW.zip') as old:
        for n in ['GD5434-Edge_Cuts.gm1','GD5434-PTH.drl','GD5434-NPTH.drl']:
            assert normal(a[n],True)==normal(old.read(n),True),n
    report={'revision':'003','date':'2026-12-13','members_per_zip':12,
            'archive_sha256':{k:sha256(v.read_bytes()).hexdigest() for k,v in archives.items()},
            'variant_differences':differences,'outline_and_drills_match_revision_002':True,
            'copper_setback_mm':{},'mask_windows_per_side':3}
    with tempfile.TemporaryDirectory(prefix='543xvl-cam-') as tmp:
        tmp=Path(tmp)
        for n,data in a.items():
            assert Path(n).name==n
            (tmp/n).write_bytes(data)
        gerbers={p.name:GerberFile.open(p) for p in tmp.iterdir() if p.suffix not in ['.txt','.drl']}
        assert len(gerbers)==8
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
        assert len(plated.objects)==420 and len(nonplated.objects)==0
        assert min(o.tool.diameter for o in plated.objects)==.3
        report['pth_holes']=420;report['npth_holes']=0
        report['drill_diameters_mm']=dict(sorted(Counter(o.tool.diameter for o in plated.objects).items()))
    report['status']='PASS - independent CAM parsing, not factory acceptance'
    (ROOT/'validation/manufacturing-003.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('PASS: both 003 archives, six continuous mask windows, four copper setbacks, outline and 420 holes')


if __name__=='__main__':
    main()
