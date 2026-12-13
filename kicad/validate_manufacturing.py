"""Independently parse the revision 004 Gerber/Excellon release archives.

Run with Python 3.10+ and gerbonara 1.6.3 (pip install gerbonara==1.6.3).
Does not modify CAD or archives; writes validation/manufacturing-004.json.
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
    archives={name:ROOT.parent/'gerber'/f'543xVL-004-U7-{name}.zip' for name in ['DW','NS']}
    contents={}
    for name,path in archives.items():
        with ZipFile(path) as z:
            assert z.testzip() is None
            contents[name]={n:z.read(n) for n in z.namelist()}
        assert len(contents[name])==12
        # Git may check the text file out with CRLF on Windows; line endings
        # do not change the fabrication instructions stored in the ZIP.
        assert contents[name]['FABRICATION.txt'].decode('utf-8').splitlines()==(
            ROOT.parent/'gerber/543xVL-004-FABRICATION.txt').read_text(encoding='utf-8').splitlines()
    a,b=contents['DW'],contents['NS']
    assert a.keys()==b.keys()
    differences=sorted(n for n in a if normal(a[n])!=normal(b[n]))
    assert differences==['ASSEMBLY.txt','GD5434-F_Paste.gtp']
    with ZipFile(ROOT.parent/'gerber/543xVL-003-U7-DW.zip') as old:
        previous_drills=old.read('GD5434-PTH.drl')
        for n in ['GD5434-Edge_Cuts.gm1','GD5434-NPTH.drl',
                  'GD5434-F_Cu.gtl','GD5434-B_Cu.gbl','GD5434-F_Mask.gts',
                  'GD5434-B_Mask.gbs','GD5434-B_Silkscreen.gbo','GD5434-F_Paste.gtp']:
            assert normal(a[n],True)==normal(old.read(n),True),n
    report={'revision':'004','date':'2026-12-13','members_per_zip':12,
            'archive_sha256':{k:sha256(v.read_bytes()).hexdigest() for k,v in archives.items()},
            'variant_differences':differences,'outline_copper_mask_back_silk_and_stencil_match_003':True,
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
        (tmp/'previous-PTH.drl').write_bytes(previous_drills)
        previous=ExcellonFile.open(tmp/'previous-PTH.drl')
        def holes(drill):
            return Counter((round(o.x,6),round(o.y,6),round(o.tool.diameter,6)) for o in drill.objects)
        old_holes,new_holes=holes(previous),holes(plated)
        mechanical=json.loads((ROOT/'validation/mechanical-004.json').read_text(encoding='utf8'))
        before,after=Counter(),Counter()
        for ref in ['J1','JP1','JP2','JP3']:
            data=mechanical['connectors'][ref]
            for p in data['pad_centres_mm']:
                # KiCad's decimal Excellon export rounds coordinates to 1 um.
                # Match each CAD centre to exactly one old hole within half an
                # export unit, then require the new hole at the SAME CAM centre.
                x,y=p['board']
                matches=[h for h in old_holes if h[2]==1.0 and
                         abs(h[0]-x)<=.000501 and abs(h[1]+y)<=.000501]
                assert len(matches)==1,(ref,p,matches)
                hx,hy,_=matches[0]
                before[(hx,hy,1.0)]+=1;after[(hx,hy,data['drill_mm'])]+=1
        assert old_holes-new_holes==before and new_holes-old_holes==after, {
            'unexpected_old':list(((old_holes-new_holes)-before).items()),
            'missing_old':list((before-(old_holes-new_holes)).items()),
            'unexpected_new':list(((new_holes-old_holes)-after).items())}
        assert sum(before.values())==25
        report['changed_drills_from_003']=25
        report['other_drills_unchanged']=True
        assert len(plated.objects)==420 and len(nonplated.objects)==0
        assert min(o.tool.diameter for o in plated.objects)==.3
        report['pth_holes']=420;report['npth_holes']=0
        report['drill_diameters_mm']=dict(sorted(Counter(o.tool.diameter for o in plated.objects).items()))
    report['status']='PASS - independent CAM parsing, not factory acceptance'
    (ROOT/'validation/manufacturing-004.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('PASS: both 004 archives, six continuous mask windows, four copper setbacks, outline and 420 holes')


if __name__=='__main__':
    main()
