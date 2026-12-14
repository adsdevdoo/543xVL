"""Extract the exact PCB outline, J1 holes and selector positions with KiCad 9 Python."""
from hashlib import sha256
import json
from pathlib import Path
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1]
def xy(v):return [v.x/1e6,v.y/1e6]
source=ROOT/'kicad/GD5434.kicad_pcb';b=p.LoadBoard(str(source))
edges=[]
for e in b.GetDrawings():
    if e.GetLayer()!=p.Edge_Cuts:continue
    item={'start':xy(e.GetStart()),'end':xy(e.GetEnd())}
    if e.GetShape()==p.SHAPE_T_ARC:item['mid']=xy(e.GetArcMid())
    elif e.GetShape()!=p.SHAPE_T_SEGMENT:raise ValueError('Unsupported board edge')
    edges.append(item)
refs={f.GetReference():f for f in b.GetFootprints()}
data={'revision':'006','pcb_sha256':sha256(source.read_bytes()).hexdigest(),'thickness_mm':b.GetDesignSettings().GetBoardThickness()/1e6,
      'edges':edges,'j1_holes':[{'at':xy(pad.GetPosition()),'diameter':pad.GetDrillSize().x/1e6,'number':pad.GetNumber()} for pad in refs['J1'].Pads()],
      'selectors':{r:xy(refs[r].GetPosition()) for r in ['JP4','SW1']}}
(ROOT/'mechanical/board-geometry.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8',newline='\n')
print('Exported exact board outline and J1 datums')
