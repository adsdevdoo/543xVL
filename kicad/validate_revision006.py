"""Prove the exact 005 -> 006 resistor/revision delta and schematic/PCB parity."""
from collections import defaultdict
from hashlib import sha256
import json,re,subprocess,sys,tempfile
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as p
import wx
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engineering.sexpr import read,items,one
BASE='02a1678fb458ff370440ca9836be2122ec7001b9'
CHANGES={'R30':('1K','100'),'R34':('1K','100'),'R31':('12K','4.7K'),
         'R33':('10K','4.7K'),'R35':('12K','4.7K'),'R50':('1','0'),'R51':('1','0')}
QUIET=wx.LogNull()
def baseline(name):return subprocess.check_output(['git','-C',str(ROOT),'show',BASE+':'+name]).decode('utf8')
def expected_tree(text,kind):
    tree=read(text)
    for n in items(tree,kind):
        props={x[1]:x for x in items(n,'property')}
        ref=props.get('Reference',[None,None,None])[2]
        if ref in CHANGES:
            old,new=CHANGES[ref];assert props['Value'][2]==old
            props['Value'][2]=new
    def transform(n):
        if not isinstance(n,list):return n
        if n[:1]==['rev'] and n[1]=='005':n[1]='006'
        if n[:1]==['date'] and n[1]=='2026-12-13':n[1]='2026-12-14'
        if n[:1] in [['gr_text'],['text']]:
            n[1]=n[1].replace('MK-543xVL-005','MK-543xVL-006').replace('REV 005 SERVICE','REV 006 SERVICE')
        return [transform(x) for x in n]
    return transform(tree)
def main():
    for name,kind in [('GD5434.kicad_pcb','footprint'),('GD5434.kicad_sch','symbol')]:
        path=ROOT/'kicad'/name
        assert read(path.read_text(encoding='utf8'))==expected_tree(baseline('kicad/'+name),kind),('Unexpected CAD change',name)
    board=p.LoadBoard(str(ROOT/'kicad/GD5434.kicad_pcb'));fps={f.GetReference():f for f in board.GetFootprints() if not f.IsBoardOnly()}
    for ref,(_,val) in CHANGES.items():
        assert fps[ref].GetValue()==val
        lib=read((ROOT/f'kicad/Original.pretty/{ref}.kicad_mod').read_text(encoding='utf8'))
        assert next(x[2] for x in items(lib,'property') if x[1]=='Value')==val
    cli=Path(sys.executable).with_name('kicad-cli.exe')
    if not cli.exists():cli=Path('kicad-cli')
    with tempfile.TemporaryDirectory() as tmp:
        xml=Path(tmp)/'nets.xml'
        subprocess.run([str(cli),'sch','export','netlist','--format','kicadxml','--output',str(xml),str(ROOT/'kicad/GD5434.kicad_sch')],check=True,capture_output=True)
        sch=ET.parse(xml).getroot();groups=defaultdict(set)
        for ref,f in fps.items():
            for pad in f.Pads():
                if pad.GetNetCode():groups[pad.GetNetname()].add((ref,pad.GetNumber()))
        schgroups=sorted(sorted(set((n.get('ref'),n.get('pin')) for n in net.findall('node') if not n.get('ref').startswith('#'))) for net in sch.findall('nets/net'))
        assert sorted(sorted(v) for v in groups.values())==schgroups
        assert sorted((c.get('ref'),c.findtext('value')) for c in sch.findall('components/comp'))==sorted((r,f.GetValue()) for r,f in fps.items())
    report={'revision':'006','baseline_commit':BASE,'pcb_sha256':sha256((ROOT/'kicad/GD5434.kicad_pcb').read_bytes()).hexdigest(),
      'cad_components':len(fps),'electrical_pin_groups':len(groups),'track_via_objects':len(list(board.GetTracks())),
      'value_changes':{r:{'before':a,'after':b} for r,(a,b) in CHANGES.items()},
      'copper_pad_drill_zone_and_net_geometry_unchanged':True,'only_expected_cad_changes':True,
      'reviewed_geometry_delta_matches':True,'status':'PASS - exact seven resistor changes and revision labels; physical qualification pending'}
    assert len(fps)==143 and len(groups)==366 and report['track_via_objects']==3887
    for name in ['revision-006-changes','geometry']:(ROOT/f'kicad/validation/{name}.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    netreport={'revision':'006','pcb_sha256':report['pcb_sha256'],'schematic_board_pin_groups_match':True,'electrical_pin_groups':366,
               'schematic_board_component_values_match':True,'components':143,'electrical_pin_groups_unchanged_from_005':True}
    (ROOT/'kicad/validation/netlist.json').write_text(json.dumps(netreport,indent=2)+'\n',encoding='utf8')
    print('PASS: exact seven resistor/revision changes; all copper, drills, positions and 366 nets unchanged; schematic/PCB parity')
if __name__=='__main__':main()
