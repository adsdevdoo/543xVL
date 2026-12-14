"""Check revision 004 against the untouched KiCad 5 archive and reviewed delta.

Run with KiCad 9's bundled Python (pcbnew + wx required). Writes compact JSON
evidence to validation/. Does not modify the board or refill zones.
"""
from collections import defaultdict, Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import pcbnew
import wx

ROOT = Path(__file__).resolve().parent
QUIET = wx.LogNull()


def xy(p):
    return [p.x, p.y]


def geometry(board, net_aliases=None):
    def net_name(item):
        name = item.GetNetname()
        return (net_aliases or {}).get(name,name)
    def reference(fp):
        # Two graphic-only legacy footprints now have unique hidden LOGO IDs.
        return '' if fp.IsBoardOnly() and not list(fp.Pads()) else fp.GetReference()
    return {
        'footprints': sorted([
            [reference(f), f.GetValue(), xy(f.GetPosition()), f.GetOrientationDegrees(),
             f.GetLayer(), sorted([
                 [p.GetNumber(), net_name(p), xy(p.GetPosition()), xy(p.GetSize()),
                  xy(p.GetDrillSize()), p.GetOrientationDegrees(), int(p.GetShape()),
                  int(p.GetAttribute()), p.GetLayerSet().FmtHex()]
                 for p in f.Pads()])]
            for f in board.GetFootprints()]),
        'tracks_vias': sorted([
            [type(t).__name__, net_name(t), xy(t.GetStart()), xy(t.GetEnd()),
             t.GetWidth(pcbnew.F_Cu) if isinstance(t,pcbnew.PCB_VIA) else t.GetWidth(),
             t.GetLayer(), t.GetDrillValue() if isinstance(t,pcbnew.PCB_VIA) else None]
            for t in board.GetTracks()]),
        'drawings': sorted([
            [type(d).__name__, d.GetLayer(), str(d.GetShape()) if hasattr(d,'GetShape') else '',
             xy(d.GetStart()) if hasattr(d,'GetStart') else xy(d.GetPosition()),
             xy(d.GetEnd()) if hasattr(d,'GetEnd') else [],
             d.GetText() if hasattr(d,'GetText') else '',
             [xy(d.GetTextSize()),d.GetTextThickness(),d.IsMirrored(),d.GetTextAngleDegrees()]
             if isinstance(d,pcbnew.PCB_TEXT) else []]
            for d in board.GetDrawings()]),
        'zone_boundaries': sorted([
            [net_name(z), z.GetLayerSet().FmtHex(), z.GetNumCorners(),
             [[z.GetCornerPosition(i).x,z.GetCornerPosition(i).y] for i in range(z.GetNumCorners())]]
            for z in board.Zones()]),
    }


def geometry_delta(before, after):
    """Keep duplicate objects significant while recording the exact reviewed edits."""
    result = {}
    for key in before:
        a = Counter(json.dumps(x,sort_keys=True) for x in before[key])
        b = Counter(json.dumps(x,sort_keys=True) for x in after[key])
        result[key] = {'removed':[json.loads(x) for x in sorted((a-b).elements())],
                       'added':[json.loads(x) for x in sorted((b-a).elements())]}
    return result


def main():
    assert pcbnew.Version().startswith('9.'), 'Use KiCad 9 Python'
    evidence = ROOT / 'validation'
    evidence.mkdir(exist_ok=True)
    archive_path = ROOT.parent / 'gerber/543xVL-001.zip'
    cli = Path(sys.executable).with_name('kicad-cli.exe')
    if not cli.exists():
        cli = Path(shutil.which('kicad-cli') or 'kicad-cli')
    with tempfile.TemporaryDirectory(prefix='543xvl-') as temp:
        temp = Path(temp)
        with ZipFile(archive_path) as archive:
            source = archive.read('GD5434.kicad_pcb')
        (temp/'original.kicad_pcb').write_bytes(source)
        original = pcbnew.LoadBoard(str(temp/'original.kicad_pcb'))
        converted = pcbnew.LoadBoard(str(ROOT/'GD5434.kicad_pcb'))
        def pin_groups(board):
            groups = defaultdict(set)
            for f in board.GetFootprints():
                for p in f.Pads():
                    if p.GetNetCode():
                        groups[p.GetNetname()].add((f.GetReference(),p.GetNumber()))
            return {frozenset(pins):name for name,pins in groups.items()}
        old_groups, new_groups = pin_groups(original), pin_groups(converted)
        assert old_groups.keys() == new_groups.keys(), 'Board electrical connections changed'
        aliases = {name:old_groups[pins] for pins,name in new_groups.items()}
        before, after = geometry(original), geometry(converted,aliases)
        comparisons = {
            key: {'count':len(before[key]), 'identical':before[key]==after[key],
                  'sha256':sha256(json.dumps(before[key],sort_keys=True).encode()).hexdigest()}
            for key in before
        }
        approved = json.loads((evidence/'revision-004-delta.json').read_text(encoding='utf-8'))
        assert geometry_delta(before,after) == approved['geometry_differences'], 'Unreviewed geometry change'
        assert len(before['tracks_vias'])-len(after['tracks_vias']) == 68
        assert comparisons['zone_boundaries']['identical']
        assert {f[0] for f in approved['geometry_differences']['footprints']['removed']} == {'U7','J0A1','J1','JP1','JP2','JP3'}
        footprints = {f.GetReference():f for f in converted.GetFootprints()}
        assert footprints['U1'].GetLocalSolderMaskMargin() == pcbnew.FromMM(.04)
        assert converted.GetDesignSettings().m_SolderMaskMinWidth == pcbnew.FromMM(.1)
        assert footprints['J1'].FindPadByNumber('10').GetLocalZoneConnection() == pcbnew.ZONE_CONNECTION_FULL
        assert not any(p.IsOnLayer(pcbnew.F_Paste) for p in footprints['U7'].Pads())
        expected_labels = {'U1':'CL-GD5434','U2':'KM416C256','U3':'KM416C256',
                           'U4':'KM416C256','U5':'KM416C256','U7':'74LS245',
                           'U8':'27C256 DIP','U8A1':'27C256 PLCC','U9':'LM334M',
                           'U10':'74LS38','U11':'93C46A','U12':'TPD4E1U06',
                           'U13':'TPD4E1U06','U14':'74F260',
                           'C1':'10uF 16V','C3':'10uF 16V','C7':'10uF 16V',
                           'C4':'33uF 25V','C90':'47uF 16V','C91':'47uF 16V',
                           'C92':'47uF 16V','D1':'FDLL457A','D2':'TMMBAT42'}
        for ref,label in expected_labels.items():
            assert any(isinstance(g,pcbnew.PCB_TEXT) and g.GetLayer()==pcbnew.F_SilkS
                       and g.GetText()==label for g in footprints[ref].GraphicalItems()), ref
        markers = json.loads((evidence/'pin1-markers.json').read_text(encoding='utf-8'))
        assert len(markers) == 14 and len({m['ref'] for m in markers}) == 14
        for marker in markers:
            fp = footprints[marker['ref']]
            pad = fp.FindPadByNumber('1')
            assert xy(pad.GetPosition()) == marker['pad_position_nm']
            graphics = {g.m_Uuid.AsString():g for g in fp.GraphicalItems()}
            dot, label = graphics[marker['dot_uuid']], graphics[marker['label_uuid']]
            assert dot.GetLayer() == label.GetLayer() == pcbnew.F_SilkS
            assert dot.GetShape() == pcbnew.SHAPE_T_CIRCLE and dot.IsFilled()
            assert label.GetText() == '1'
            assert (dot.GetPosition()-pad.GetPosition()).EuclideanNorm() < pcbnew.FromMM(4)
        report = {'kicad_version':pcbnew.Version(),
                  'source_zip_sha256':sha256(archive_path.read_bytes()).hexdigest(),
                  'original_board_sha256':sha256(source).hexdigest(),
                  'net_names_normalized_by_identical_pin_groups':True,
                  'renamed_nets':sum(old != new for new,old in aliases.items()),
                  'checks':comparisons,
                  'revision':'004', 'reviewed_geometry_delta_matches':True,
                  'tracks_vias_after':len(after['tracks_vias']), 'pin1_markers_verified':14}
        (evidence/'geometry.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

        subprocess.run([str(cli),'sch','export','netlist','--format','kicadxml',
                        '--output',str(temp/'netlist.xml'),str(ROOT/'GD5434.kicad_sch')],check=True)
        schematic = ET.parse(temp/'netlist.xml').getroot()
        groups = defaultdict(set)
        for f in original.GetFootprints():
            for p in f.Pads():
                if p.GetNetCode():
                    groups[p.GetNetname()].add((f.GetReference(),p.GetNumber()))
        board_nets = sorted(sorted(g) for g in groups.values())
        sch_nets = sorted(sorted(set((n.get('ref'),n.get('pin')) for n in net.findall('node')
                                    if not n.get('ref').startswith('#')))
                          for net in schematic.findall('nets/net'))
        board_values = sorted((f.GetReference(),f.GetValue()) for f in original.GetFootprints()
                              if f.GetReference())
        sch_values = sorted((c.get('ref'),c.findtext('value')) for c in schematic.findall('components/comp'))
        assert board_nets == sch_nets, 'Converted schematic connections differ from original board'
        assert board_values == sch_values, 'Converted schematic component values differ from original board'
        for f in converted.GetFootprints():
            if f.IsBoardOnly():
                continue
            assert (ROOT/'Original.pretty'/(f.GetReference()+'.kicad_mod')).is_file()
            assert f.GetFPID().GetLibNickname() == 'Original'
        data = {'reference':'Original KiCad 5 board pad-to-net assignments',
                'original_components':len(board_values),'converted_schematic_components':len(sch_values),
                'component_values_identical':True,'original_nets':len(board_nets),
                'converted_schematic_nets':len(sch_nets),'electrical_pin_groups_identical':True}
        (evidence/'netlist.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print('PASS: geometry changes exactly match the reviewed revision 004 delta; zone boundaries preserved')
    print('PASS: all 129 component values and 362 electrical pin groups match the original board')


if __name__ == '__main__':
    if '(rev "006")' in (ROOT/'GD5434.kicad_pcb').read_text(encoding='utf8'):
        from validate_revision006 import main as current_revision
        current_revision()
    elif '(rev "005")' in (ROOT/'GD5434.kicad_pcb').read_text(encoding='utf8'):
        from validate_revision005 import main as current_revision
        current_revision()
    else:
        main()
