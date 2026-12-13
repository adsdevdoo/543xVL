"""Check selected connector grids, drills and nominal bodies, using KiCad 9 Python.

Drawing comparison only; does not establish chassis fit or factory acceptance.
Writes validation/mechanical-005.json. Dimensions are from the linked originals
in ../datasheets; see ../gerber/MECHANICAL.md for the limits of this check.
"""
from pathlib import Path
from hashlib import sha256
import json, math
import pcbnew, wx

ROOT=Path(__file__).resolve().parent
QUIET=wx.LogNull()

def main():
    b=pcbnew.LoadBoard(str(ROOT/'GD5434.kicad_pcb'))
    fps={f.GetReference():f for f in b.GetFootprints()}
    assert b.GetTitleBlock().GetRevision()=='005'
    report={'revision':'005','date':'2026-12-13','pcb_sha256':sha256((ROOT/'GD5434.kicad_pcb').read_bytes()).hexdigest(),
            'connectors':{},'physical_chassis_fit_verified':False}
    expected={'J1':(15,1.1),'J2':(26,1.016),'JP1':(2,1.02),'JP2':(2,1.02),'JP3':(6,1.02),'JP4':(2,1.02),'U8':(28,.8)}
    def xy(p):return [round(p.x/1e6,6),round(p.y/1e6,6)]
    def close(a,c):assert abs(a-c)<1e-5,(a,c)
    for ref,(count,drill) in expected.items():
        f=fps[ref];pads=[p for p in f.Pads() if ref!='J1' or p.GetNumber()!='0']
        assert len(pads)==count
        for p in pads:assert xy(p.GetDrillSize())==[drill,drill]
        report['connectors'][ref]={'position_mm':xy(f.GetPosition()),'rotation_deg':f.GetOrientationDegrees(),
            'signal_holes':count,'drill_mm':drill,'pad_centres_mm':[
                {'pin':p.GetNumber(),'local':xy(p.GetFPRelativePosition()),'board':xy(p.GetPosition())} for p in pads]}
        if ref=='J1':
            rows=sorted({xy(p.GetFPRelativePosition())[1] for p in pads})
            assert len(rows)==3
            close(rows[1]-rows[0],2.54);close(rows[2]-rows[1],2.54)
            row_x=[sorted(xy(p.GetFPRelativePosition())[0] for p in pads if xy(p.GetFPRelativePosition())[1]==y) for y in rows]
            assert all(len(r)==5 for r in row_x)
            for r in row_x:
                for a,c in zip(r,r[1:]):close(c-a,2.29)
            close(row_x[1][0]-row_x[0][0],1.145)
            mounts=[p for p in f.Pads() if p.GetNumber()=='0'];assert len(mounts)==2
            assert all(xy(p.GetDrillSize())==[3.2,3.2] for p in mounts)
            mx=sorted(xy(p.GetFPRelativePosition())[0] for p in mounts)
            close(mx[1]-mx[0],25)
            centre=sum(mx)/2
            # Difference from factory drawing after aligning the two mount centres.
            close(abs(sum(row_x[0])/5-centre),.265)
            assert abs(.265-.25)<=.05 and abs(rows[1]-1.42)<=.05
            report['connectors'][ref].update(mount_spacing_mm=25.0,drawing_mount_spacing_mm=24.99,
                max_grid_offset_from_drawing_mm=.0405,nominal_flange_x_mm=258.318+11.43,
                nominal_flange_y_mm=81.226,pcb_right_edge_x_mm=265.43,
                flange_overhang_mm=round(258.318+11.43-265.43,6))
        else:
            pts=[xy(p.GetFPRelativePosition()) for p in pads]
            xs=sorted({p[0] for p in pts});ys=sorted({p[1] for p in pts})
            assert len(pts)==len(xs)*len(ys)
            pitchx=15.24 if ref=='U8' else 2.54
            for a,c in zip(xs,xs[1:]):close(c-a,pitchx)
            for a,c in zip(ys,ys[1:]):close(c-a,2.54)
            report['connectors'][ref].update(grid_columns=len(xs),grid_rows=len(ys),
                x_span_mm=round(xs[-1]-xs[0],6),y_span_mm=round(ys[-1]-ys[0],6))
    sw=fps['SW1'];pads=list(sw.Pads());signals=[q for q in pads if q.GetNumber()]
    assert sorted((q.GetNumber(),xy(q.GetFPRelativePosition())) for q in signals)==[
        ('1',[-2.5,-2.75]),('2',[0.0,-2.75]),('3',[2.5,-2.75])]
    assert all(xy(q.GetSize())==[1.25,2.5] and not q.GetDrillSize().x for q in signals)
    pegs=[q for q in pads if not q.GetNumber()]
    assert len(pegs)==2 and all(q.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH and xy(q.GetDrillSize())==[.9,.9] for q in pegs)
    assert sorted(xy(q.GetFPRelativePosition()) for q in pegs)==[[-3.4,0.0],[3.4,0.0]]
    report['connectors']['SW1']={'part':'JS102011SAQN','signal_pitch_mm':2.5,'signal_pads_mm':[1.25,2.5],
        'npth_diameter_mm':.9,'npth_pitch_mm':6.8,'datasheet':'ck/JS-series-2022.pdf, page 5',
        'position_mm':xy(sw.GetPosition()),'check':'Nominal body plus actuator envelope; no manual-access/chassis certification'}
    # Nominal rectangular body envelopes, transformed from footprint coordinates.
    # J1 includes the front shell projection. U8 uses the full socket, not just ROM.
    boxes={'J1':(-4.315-30.81/2,12.85-14.8,-4.315+30.81/2,12.85+5.8),
           'J2':(1.27-9.27/2,15.24-40.64/2,1.27+9.27/2,15.24+40.64/2),
           'JP1':(-1.27,-1.27,1.27,3.81),'JP2':(-1.27,-1.27,1.27,3.81),
           'JP3':(-1.27,-1.27,3.81,6.35),'JP4':(-1.27,-1.27,1.27,3.81),
           'U8':(7.62-17.65/2,16.51-35.56/2,7.62+17.65/2,16.51+35.56/2),
           'SW1':(-4.5,-1.8,4.5,3.8)}
    for ref,(x1,y1,x2,y2) in boxes.items():
        f=fps[ref];angle=-math.radians(f.GetOrientationDegrees());cx,cy=xy(f.GetPosition())
        pts=[(cx+x*math.cos(angle)-y*math.sin(angle),cy+x*math.sin(angle)+y*math.cos(angle)) for x,y in [(x1,y1),(x1,y2),(x2,y1),(x2,y2)]]
        bb=[min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts),max(y for x,y in pts)]
        overlaps=[];nearest=[]
        for other,of in fps.items():
            if other==ref or other in ['J0A1','J0B1','NT1','U8A1'] or of.IsBoardOnly():continue
            outlines=[g.GetBoundingBox() for g in of.GraphicalItems() if isinstance(g,pcbnew.PCB_SHAPE) and g.GetLayer()==pcbnew.F_Fab]
            if not outlines:continue
            ob=[min(g.GetLeft() for g in outlines)/1e6,min(g.GetTop() for g in outlines)/1e6,
                max(g.GetRight() for g in outlines)/1e6,max(g.GetBottom() for g in outlines)/1e6]
            dx=max(ob[0]-bb[2],bb[0]-ob[2],0);dy=max(ob[1]-bb[3],bb[1]-ob[3],0)
            if dx==dy==0:overlaps.append(other)
            nearest.append((round(math.hypot(dx,dy),6),other))
        report['connectors'][ref].update(nominal_body_bounds_mm=[round(v,6) for v in bb],
            fab_outline_overlaps=overlaps,nearest_fab_outlines=sorted(nearest)[:3])
        assert not overlaps,(ref,overlaps)
    report['status']='PASS - nominal drawing/grid and body-envelope checks; chassis sample and finished-hole tolerances still required'
    (ROOT/'validation/mechanical-005.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print('PASS: connector pin grids and drills; no nominal selected-body / other F.Fab overlaps (exclusive PLCC excluded).')

if __name__=='__main__':main()
