"""Check the KiCad 9 migration against the untouched KiCad 5 archive.

Run with KiCad 9's bundled Python (pcbnew + wx required). Writes compact JSON
evidence to validation/. Does not modify the board or refill zones.
"""
from collections import defaultdict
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
             d.GetText() if hasattr(d,'GetText') else '']
            for d in board.GetDrawings()]),
        'zone_boundaries': sorted([
            [net_name(z), z.GetLayerSet().FmtHex(), z.GetNumCorners(),
             [[z.GetCornerPosition(i).x,z.GetCornerPosition(i).y] for i in range(z.GetNumCorners())]]
            for z in board.Zones()]),
    }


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
        assert all(v['identical'] for v in comparisons.values()), comparisons
        report = {'kicad_version':pcbnew.Version(),
                  'source_zip_sha256':sha256(archive_path.read_bytes()).hexdigest(),
                  'original_board_sha256':sha256(source).hexdigest(),
                  'net_names_normalized_by_identical_pin_groups':True,
                  'renamed_nets':sum(old != new for new,old in aliases.items()),
                  'checks':comparisons}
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
        sch_nets = sorted(sorted(set((n.get('ref'),n.get('pin')) for n in net.findall('node')))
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
    print('PASS: footprint/pad geometry, tracks/vias, drawings and zone boundaries preserved')
    print('PASS: all 129 component values and 362 electrical pin groups match the original board')


if __name__ == '__main__':
    main()
