"""Create deliberately damaged PCB copies for checker tests; never edit the source."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import pcbnew
ROOT=Path(__file__).resolve().parents[1]


def create(output):
    source=ROOT/'kicad/GD5434.kicad_pcb';original=source.read_bytes();cases=[]
    for name in ['baseline','open_md0','short_u7_isa','missing_md0_via']:
        directory=output/name;directory.mkdir(parents=True,exist_ok=True)
        target=directory/source.name
        shutil.copyfile(source.parent/'fp-lib-table',directory/'fp-lib-table')
        shutil.copytree(source.parent/'Original.pretty',directory/'Original.pretty',dirs_exist_ok=True)
        for extension in ['kicad_pro','kicad_dru']:
            shutil.copyfile(source.with_suffix('.'+extension),target.with_suffix('.'+extension))
        board=pcbnew.LoadBoard(str(source));detail={}
        if name=='open_md0':
            tracks=[t for t in board.GetTracks() if t.GetNetname()=='/MD0' and t.GetClass()=='PCB_TRACK']
            item=max(tracks,key=lambda t:t.GetLength())
            detail={'net':item.GetNetname(),'uuid':item.m_Uuid.AsString(),'length_mm':pcbnew.ToMM(item.GetLength()),
                    'start_mm':[pcbnew.ToMM(item.GetStart().x),pcbnew.ToMM(item.GetStart().y)],
                    'end_mm':[pcbnew.ToMM(item.GetEnd().x),pcbnew.ToMM(item.GetEnd().y)],'layer':item.GetLayerName()}
            board.Remove(item)
        elif name=='short_u7_isa':
            fp=board.FindFootprintByReference('U7');pads={p.GetNumber():p for p in fp.Pads()}
            item=pcbnew.PCB_TRACK(board);item.SetStart(pads['2'].GetPosition());item.SetEnd(pads['3'].GetPosition())
            item.SetWidth(pcbnew.FromMM(.25));item.SetLayer(pcbnew.F_Cu);item.SetNetCode(pads['2'].GetNetCode());board.Add(item)
            detail={'pins':['U7.2','U7.3'],'nets':[pads[n].GetNetname() for n in ['2','3']]}
        elif name=='missing_md0_via':
            item=next(t for t in board.GetTracks() if t.GetNetname()=='/MD0' and t.GetClass()=='PCB_VIA')
            at=item.GetPosition();detail={'net':'/MD0','uuid':item.m_Uuid.AsString(),'at_board_mm':[pcbnew.ToMM(at.x),pcbnew.ToMM(at.y)]}
            board.Remove(item)
        if name=='baseline':target.write_bytes(original)
        else:pcbnew.SaveBoard(str(target),board)
        cases.append({'case':name,'pcb':str(target),'detail':detail,'sha256':sha256(target.read_bytes()).hexdigest()})
    if source.read_bytes()!=original:raise ValueError('Canonical PCB changed during fixture generation')
    (output/'fixtures.json').write_text(json.dumps(cases,indent=2)+'\n',encoding='utf8')
    print('Created only temporary damaged fixtures:',output)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();create(a.output.resolve())
