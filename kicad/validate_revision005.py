"""Validate the intentional 004 -> 005 electrical/geometry changes with KiCad 9 Python.

Requires baseline commit 03733db in the local Git checkout. Does not modify CAD.
DRC/ERC are separate checks; this audit proves the scope of the hardware change.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json, re, subprocess, sys, tempfile
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as p
import wx
from validate_conversion import geometry, geometry_delta

ROOT=Path(__file__).resolve().parent
BASE='03733dbb5a83b9ace5f4edd46fac8e6c2945c310'
QUIET=wx.LogNull()
ADDED={'D3','R102','R103','R104','SW1','JP4',*[f'TP{i}' for i in range(1,9)]}

def main():
    source=ROOT/'GD5434.kicad_pcb';text=source.read_text(encoding='utf8')
    current=p.LoadBoard(str(source));assert current.GetTitleBlock().GetRevision()=='005'
    ids=re.findall(r'\(uuid "([^"]+)"\)',text);assert len(ids)==len(set(ids)),'Duplicate PCB UUID'
    with tempfile.TemporaryDirectory() as tmp:
        previous=Path(tmp)/'previous.kicad_pcb'
        oldbytes=subprocess.check_output(['git','-C',str(ROOT),'show',f'{BASE}:kicad/GD5434.kicad_pcb'])
        previous.write_bytes(oldbytes);old=p.LoadBoard(str(previous))
        before=geometry(old);after=geometry(current);delta=geometry_delta(before,after)
        oldfp={f.GetReference():f for f in old.GetFootprints() if not f.IsBoardOnly()}
        newfp={f.GetReference():f for f in current.GetFootprints() if not f.IsBoardOnly()}
        assert set(newfp)-set(oldfp)==ADDED and set(oldfp)<=set(newfp)
        bf={r[0]:r for r in before['footprints'] if r[0]};af={r[0]:r for r in after['footprints'] if r[0]}
        # The sole change to an existing pad's net is DIP pin 1 (VPP/A15).
        pin=next(x for x in bf['U8'][5] if x[0]=='1');assert pin[1]=='VCC';pin[1]='/ROM_BANK'
        assert all(bf[ref]==af[ref] for ref in oldfp),'Unexpected old footprint/pad/value change'
        assert before['zone_boundaries']==after['zone_boundaries']
        assert [d for d in before['drawings'] if d[1]==p.Edge_Cuts]==[d for d in after['drawings'] if d[1]==p.Edge_Cuts]
        removed=delta['tracks_vias']['removed'];added=delta['tracks_vias']['added']
        assert len(removed)==3 and all(t[1]=='VCC' for t in removed)
        allowed={'VCC','GND','/ROM_BANK','/ROM_LOW','/LED_A'}
        assert all(t[1] in allowed for t in added)
        # The old ROM address/data and all timing buses retain every track/via.
        expected_removed={((224155000,100330000),(226979000,100330000)),
                          ((224155000,102997000),(224155000,100330000)),
                          ((226979000,100330000),(227789500,101140500))}
        actual_removed={(tuple(t[2]),tuple(t[3])) for t in removed}
        assert {frozenset(x) for x in actual_removed}=={frozenset(x) for x in expected_removed},removed
        def net(ref,pin):return next(q.GetNetname() for q in newfp[ref].Pads() if q.GetNumber()==pin)
        expected={'R103':{'1':'/ROM_BANK','2':'VCC'},'R104':{'1':'/ROM_LOW','2':'GND'},'JP4':{'1':'/ROM_BANK','2':'/ROM_LOW'},
                  'SW1':{'1':'/ROM_LOW','2':'/ROM_BANK'},'R102':{'1':'VCC','2':'/LED_A'},'D3':{'1':'GND','2':'/LED_A'}}
        for ref,pins in expected.items():
            for pin,name in pins.items():assert net(ref,pin)==name,(ref,pin)
        assert net('U8','1')=='/ROM_BANK' and net('U8','28')=='VCC'
        tpnets=['VCC','GND','/RESET','/EROM','/OSC','/LCLK','GND','GND']
        for n,name in enumerate(tpnets,1):
            f=newfp[f'TP{n}'];pad=list(f.Pads())[0]
            assert pad.GetNetname()==name and f.GetLayer()==p.B_Cu
            assert pad.GetSize()==p.VECTOR2I(800000,800000) and pad.IsOnLayer(p.B_Mask)
            assert f.GetAttributes() & p.FP_EXCLUDE_FROM_BOM
        assert all(newfp[r].IsDNP() for r in ['SW1','JP4','R104'])
        assert newfp['R103'].GetLayer()==p.B_Cu
        # Validate all schematic pin groups, including service additions, against actual PCB pads.
        cli=Path(sys.executable).with_name('kicad-cli.exe')
        if not cli.exists():cli=Path('kicad-cli')
        xml=Path(tmp)/'netlist.xml'
        subprocess.run([str(cli),'sch','export','netlist','--format','kicadxml','--output',str(xml),str(ROOT/'GD5434.kicad_sch')],check=True,capture_output=True)
        schematic=ET.parse(xml).getroot();groups=defaultdict(set)
        for ref,f in newfp.items():
            for q in f.Pads():
                if q.GetNetCode():groups[q.GetNetname()].add((ref,q.GetNumber()))
        board_groups=sorted(sorted(v) for v in groups.values())
        sch_groups=sorted(sorted(set((n.get('ref'),n.get('pin')) for n in net.findall('node') if not n.get('ref').startswith('#')))
                          for net in schematic.findall('nets/net'))
        assert board_groups==sch_groups,'PCB and schematic pin groups differ'
        sch_values=sorted((c.get('ref'),c.findtext('value')) for c in schematic.findall('components/comp'))
        assert sch_values==sorted((ref,f.GetValue()) for ref,f in newfp.items())
        for ref,f in newfp.items():
            assert f.GetFPID().GetLibNickname()=='Original' and (ROOT/'Original.pretty'/f'{ref}.kicad_mod').exists()
        # Compare the old electrical network after excluding the intentional U8.1 split.
        def restricted(board):
            nets=defaultdict(set)
            for f in board.GetFootprints():
                if f.GetReference() not in oldfp:continue
                for q in f.Pads():
                    pair=(f.GetReference(),q.GetNumber())
                    if q.GetNetCode() and pair!=('U8','1'):nets[q.GetNetname()].add(pair)
            return sorted(sorted(v) for v in nets.values() if v)
        assert restricted(old)==restricted(current)
    digest=sha256(source.read_bytes()).hexdigest();out=ROOT/'validation'
    oldids=re.findall(rb'\(uuid "([^"]+)"\)',oldbytes)
    report={'revision':'005','baseline_commit':BASE,'pcb_sha256':digest,'original_components_preserved':len(oldfp),
        'cad_components':len(newfp),'added_components':sorted(ADDED),'old_pad_change':{'reference':'U8','pin':'1','before':'VCC','after':'/ROM_BANK'},
        'old_component_values_and_positions_preserved':True,'old_pad_geometry_and_drills_preserved':True,
        'old_net_groups_preserved_except_u8_pin1':True,'electrical_pin_groups':len(board_groups),
        'schematic_board_values_and_pin_groups_match':True,'track_via_objects':len(after['tracks_vias']),
        'tracks_removed':removed,'tracks_added':added,'zone_boundaries_preserved':True,'outline_preserved':True,
        'duplicate_legacy_uuid_definitions_replaced':len(oldids)-len(set(oldids)),'all_current_uuids_unique':True,
        'reviewed_geometry_delta_matches':True,'status':'PASS - intentional revision 005 changes; no hardware qualification'}
    (out/'revision-005-changes.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    (out/'geometry.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    (out/'netlist.json').write_text(json.dumps({'revision':'005','pcb_sha256':digest,'schematic_board_pin_groups_match':True,
        'electrical_pin_groups':len(board_groups),'schematic_board_component_values_match':True,'components':len(newfp),
        'old_network_preserved_except_u8_pin1':True},indent=2)+'\n',encoding='utf8')
    print(f'PASS: {len(oldfp)} original components preserved; {len(ADDED)} additions; {len(board_groups)} schematic/PCB pin groups; three intentional VCC segment replacements.')

if __name__=='__main__':main()
