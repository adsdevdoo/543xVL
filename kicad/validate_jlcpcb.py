"""Validate revision 005's JLCPCB-specific geometry with KiCad 9 Python.

Does not modify CAD files. Writes validation/jlcpcb-005.json.
This is a local design check, not factory CAM acceptance or a hardware test.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import pcbnew
import wx

ROOT = Path(__file__).resolve().parent
QUIET = wx.LogNull()
MM = pcbnew.FromMM


def main():
    assert pcbnew.Version().startswith('9.')
    path = ROOT/'GD5434.kicad_pcb'
    board = pcbnew.LoadBoard(str(path))
    project = json.loads((ROOT/'GD5434.kicad_pro').read_text(encoding='utf-8'))
    settings = project['board']['design_settings']
    rules = settings['rules']
    assert not settings['drc_exclusions']
    assert board.GetTitleBlock().GetRevision() == '005'
    assert '(rev "005")' in (ROOT/'GD5434.kicad_sch').read_text(encoding='utf-8')
    assert any(isinstance(d,pcbnew.PCB_TEXT) and d.GetText() == 'MK-543xVL-005'
               for d in board.GetDrawings())
    assert rules['min_text_height'] >= 1 and rules['min_text_thickness'] >= .15
    assert rules['min_silk_clearance'] >= .15 and rules['min_clearance'] >= .1
    assert rules['solder_mask_to_copper_clearance'] >= .09
    assert board.GetCopperLayerCount() == 2
    assert board.GetDesignSettings().GetBoardThickness() == MM(1.6)
    assert '(allow_soldermask_bridges_in_footprints no)' in path.read_text(encoding='utf-8')

    fps = {f.GetReference():f for f in board.GetFootprints()}
    assert {f.GetReference() for f in board.GetFootprints()
            if f.GetAttributes() & pcbnew.FP_ALLOW_SOLDERMASK_BRIDGES} == {'J0A1','J0B1'}
    isa = list(fps['J0A1'].Pads())
    assert len(isa) == 62
    for p in isa:
        assert p.GetSize() == pcbnew.VECTOR2I(MM(1.78),MM(6.497))
        assert p.GetPosition().y-p.GetSize().y//2 == MM(124.206)
        assert MM(131.953)-(p.GetPosition().y+p.GetSize().y//2) == MM(1.25)
    for layer in [pcbnew.F_Cu,pcbnew.B_Cu]:
        xs = sorted(p.GetPosition().x for p in isa if p.IsOnLayer(layer))
        assert len(xs) == 31 and all(b-a == MM(2.54) for a,b in zip(xs,xs[1:]))
    vlb = list(fps['J0B1'].Pads())
    assert len(vlb) == 224
    vlb_setback = min(MM(131.572)-p.GetPosition().y-p.GetSize().y//2 for p in vlb)
    assert vlb_setback == MM(1.652)

    expected = {'J0A1':[(164.59,124.05,245.83,132.0)],
                'J0B1':[(27.68,124.5,42.23,131.6),(44.13,124.5,101.86,131.6)]}
    windows = []
    for ref,rects in expected.items():
        actual = []
        for g in fps[ref].GraphicalItems():
            if g.GetLayer() not in [pcbnew.F_Mask,pcbnew.B_Mask]:continue
            assert isinstance(g,pcbnew.PCB_SHAPE) and g.GetShape()==pcbnew.SHAPE_T_RECT
            assert g.IsFilled() and g.GetWidth()==0
            actual.append((g.GetLayer(),g.GetStart().x,g.GetStart().y,g.GetEnd().x,g.GetEnd().y))
            windows.append({'ref':ref,'layer':g.GetLayerName(),'bounds_mm':[
                g.GetStart().x/1e6,g.GetStart().y/1e6,g.GetEnd().x/1e6,g.GetEnd().y/1e6]})
        wanted = [(layer,*map(MM,rect)) for layer in [pcbnew.F_Mask,pcbnew.B_Mask] for rect in rects]
        assert sorted(actual)==sorted(wanted),ref

    text_count=shape_count=0
    items=[*board.GetDrawings(),*[g for f in board.GetFootprints()
                                for g in [f.Reference(),f.Value(),*f.GraphicalItems()]]]
    for g in items:
        if g.GetLayer() not in [pcbnew.F_SilkS,pcbnew.B_SilkS]:continue
        if isinstance(g,pcbnew.PCB_TEXT) and g.IsVisible():
            assert g.GetTextHeight()>=MM(1) and g.GetTextThickness()>=MM(.15),g.GetText()
            text_count+=1
        elif isinstance(g,pcbnew.PCB_SHAPE) and not g.IsFilled():
            assert g.GetWidth()>=MM(.15)
            shape_count+=1

    holes=[]
    for f in board.GetFootprints():
        for p in f.Pads():
            if p.GetDrillSize().x:holes.append(p.GetDrillSize().x/1e6)
    for t in board.GetTracks():
        if isinstance(t,pcbnew.PCB_VIA):holes.append(t.GetDrillValue()/1e6)
        else:assert t.GetWidth()>=MM(.2)
    assert len(holes)==428 and min(holes)==.3
    assert fps['U1'].GetLocalSolderMaskMargin()==MM(.04)
    assert board.GetDesignSettings().m_SolderMaskMinWidth==MM(.1)
    assert not any(p.IsOnLayer(pcbnew.F_Paste) for p in fps['U7'].Pads())
    report={'revision':'005','date':'2026-12-13','kicad_version':pcbnew.Version(),
            'pcb_sha256':sha256(path.read_bytes()).hexdigest(),
            'copper_layers':2,'thickness_mm':1.6,'isa_pads':62,
            'isa_pad_size_mm':[1.78,6.497],'isa_copper_setback_mm':1.25,
            'vlb_copper_setback_mm':vlb_setback/1e6,'mask_windows':windows,
            'mask_bridge_permission_only':['J0A1','J0B1'],
            'visible_silk_texts_checked':text_count,'unfilled_silk_shapes_checked':shape_count,
            'silk_min_height_mm':1,'silk_min_stroke_mm':.15,'silk_clearance_mm':.15,
            'drilled_holes':len(holes),'drill_diameters_mm':dict(sorted(Counter(holes).items())),
            'u1_mask_dam_nominal_mm':.12,'status':'PASS - local geometry checks',
            'factory_cam_approval':False,'hardware_bench_tested':False}
    (ROOT/'validation/jlcpcb-005.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'PASS: JLCPCB geometry, 62 ISA pads, six mask windows, {text_count} silk texts, 426 PTH + 2 NPTH holes')


if __name__=='__main__':
    main()
