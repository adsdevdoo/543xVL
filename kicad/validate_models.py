"""Resolve every assigned 3D model and refresh the model mapping (KiCad 9 Python)."""
from pathlib import Path
from hashlib import sha256
import json,os,sys
import pcbnew as p,wx

ROOT=Path(__file__).resolve().parent
quiet=wx.LogNull()
b=p.LoadBoard(str(ROOT/'GD5434.kicad_pcb'))
library=Path(os.environ.get('KICAD9_3DMODEL_DIR',str(Path(sys.executable).parents[1]/'share/kicad/3dmodels')))
rows=[]
for f in sorted(b.GetFootprints(),key=lambda x:x.GetReference()):
    for m in f.Models():
        filename=m.m_Filename.replace('${KIPRJMOD}',ROOT.as_posix()).replace('${KICAD9_3DMODEL_DIR}',library.as_posix())
        assert Path(filename).is_file(),(f.GetReference(),filename)
        rows.append({'reference':f.GetReference(),'model':m.m_Filename,'shown':m.m_Show,'dnp':f.IsDNP(),
                     'offset_mm':[m.m_Offset.x,m.m_Offset.y,m.m_Offset.z]})
(ROOT/'model-mapping.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8',newline='\n')
report={'revision':'007','pcb_sha256':sha256((ROOT/'GD5434.kicad_pcb').read_bytes()).hexdigest(),
        'model_assignments':len(rows),'models_resolved':len(rows),'status':'PASS - model paths resolve; generic/simplified models are not dimensional certification'}
(ROOT/'validation/models-007.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
print(f'PASS: {len(rows)} model assignments resolve.')
