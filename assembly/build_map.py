"""Export the actual KiCad geometry and compile a single offline assembly.html. Run with KiCad 9 Python."""
import base64
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import pcbnew as p
import wx
import generate

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
QUIET=wx.LogNull()
def xy(v):return [round(v.x/1e6,6),round(v.y/1e6,6)]
def copper_geometry(board):
    tracks=[]; vias=[]; zones=[]
    for t in board.GetTracks():
        if isinstance(t,p.PCB_VIA):
            vias.append({'at':xy(t.GetPosition()),'size':t.GetWidth(p.F_Cu)/1e6,'drill':t.GetDrillValue()/1e6,'net':t.GetNetname()})
        else:
            item={'start':xy(t.GetStart()),'end':xy(t.GetEnd()),'width':t.GetWidth()/1e6,
                  'side':'F' if t.GetLayer()==p.F_Cu else 'B','net':t.GetNetname()}
            if isinstance(t,p.PCB_ARC):item['mid']=xy(t.GetMid())
            tracks.append(item)
    def contour(line):return [xy(line.CPoint(i)) for i in range(line.PointCount())]
    for z in board.Zones():
        if z.GetIsRuleArea():continue
        for layer in z.GetLayerSet().Seq():
            if layer not in [p.F_Cu,p.B_Cu]:continue
            poly=p.SHAPE_POLY_SET(z.GetFilledPolysList(layer))
            poly.Unfracture()
            for i in range(poly.OutlineCount()):
                zones.append({'side':'F' if layer==p.F_Cu else 'B','net':z.GetNetname(),
                              'rings':[contour(poly.COutline(i))]+[contour(poly.CHole(i,h)) for h in range(poly.HoleCount(i))]})
    return {'tracks':tracks,'vias':vias,'zones':zones}
def main():
    source=ROOT/'kicad/GD5434.kicad_pcb';board=p.LoadBoard(str(source))
    assert board.GetTitleBlock().GetRevision()==generate.SPEC['revision']
    parts=generate.source_parts(); fps={}
    for f in board.GetFootprints():
        if f.IsBoardOnly():continue
        box=f.GetBoundingBox(False,False)
        fps[f.GetReference()]={'box':[round(box.GetLeft()/1e6,6),round(box.GetTop()/1e6,6),round(box.GetWidth()/1e6,6),round(box.GetHeight()/1e6,6)],
            'side':'B' if f.GetLayer()==p.B_Cu else 'F', 'value':f.GetValue(),
            'pads':[{'number':pad.GetNumber(),'at':xy(pad.GetPosition()),'size':xy(pad.GetSize()),'angle':pad.GetOrientationDegrees(),
                     'net':pad.GetNetname() if pad.GetNetCode()>0 else '',
                     'shape':pad.GetShape(), 'drill':xy(pad.GetDrillSize()),'through':pad.GetAttribute() in [p.PAD_ATTRIB_PTH,p.PAD_ATTRIB_NPTH]} for pad in f.Pads()]}
    nets={}
    for ref,fp in fps.items():
        for pad in fp['pads']:
            if pad['net']:
                nets.setdefault(pad['net'],[]).append({'ref':ref,'pad':pad['number'],'at':pad['at'],'side':fp['side'],'through':pad['through']})
    for r in parts:
        if r['ref'] and r['ref'] not in fps:raise ValueError('No PCB footprint for '+r['id'])
    box=board.GetBoardEdgesBoundingBox(); bounds=[box.GetLeft()/1e6-4,box.GetTop()/1e6-4,box.GetWidth()/1e6+18,box.GetHeight()/1e6+8]
    drawings={}
    cli=Path(sys.executable).with_name('kicad-cli.exe')
    if not cli.exists():cli=Path('kicad-cli')
    with tempfile.TemporaryDirectory() as tmp:
        # Keep fabrication body outlines but omit their duplicated value/reference
        # text; actual silkscreen remains. This display copy never changes the PCB.
        for f in board.GetFootprints():
            for text in [f.Reference(),f.Value(),*f.GraphicalItems()]:
                if isinstance(text,p.PCB_TEXT) and text.GetLayer() in [p.F_Fab,p.B_Fab]:text.SetText('')
        display=Path(tmp)/'GD5434.kicad_pcb';p.SaveBoard(str(display),board)
        for side in ['F','B']:
            output=Path(tmp)/(side+'.svg')
            subprocess.run([str(cli),'pcb','export','svg','--output',str(output),'--layers',f'{side}.Fab,{side}.Silkscreen,Edge.Cuts',
                            '--sketch-pads-on-fab-layers','--black-and-white','--mode-single','--exclude-drawing-sheet',str(display)],check=True,capture_output=True)
            svg=output.read_text(encoding='utf8')
            svg=re.sub(r'<title>.*?</title>','<title>MK-543xVL-007 assembly geometry</title>',svg,flags=re.S)
            svg=re.sub(r'viewBox="[^"]+"','viewBox="'+' '.join(map(str,bounds))+'"',svg,count=1)
            svg=re.sub(r'width="[\d.]+mm" height="[\d.]+mm"','width="'+str(bounds[2])+'mm" height="'+str(bounds[3])+'mm"',svg,count=1)
            # KiCad uses drawing coordinates in mm; keep them for clickable overlays.
            drawings[side]='data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()
    data={'spec':generate.SPEC,'parts':parts,'footprints':fps,'nets':dict(sorted(nets.items())),'copper':copper_geometry(board),'bounds':bounds,'drawings':drawings,
          'source_hashes':{str(path.relative_to(ROOT)).replace('\\','/'):sha256(path.read_bytes()).hexdigest() for path in [source,ROOT/'gerber/543xVL-007.csv',HERE/'variants.json']}}
    compact=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    html=(HERE/'template.html').read_text(encoding='utf8').replace('/*__ENGINE__*/',(HERE/'engine.js').read_text(encoding='utf8')).replace('/*__APP__*/',(HERE/'app.js').read_text(encoding='utf8')).replace('__DATA__',compact)
    (HERE/'assembly.html').write_text(html,encoding='utf8',newline='\n')
    (HERE/'board-data.json').write_text(json.dumps({k:v for k,v in data.items() if k!='drawings'},indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    print('Built offline map:',len(fps),'footprints,',len(parts),'purchase rows')

if __name__=='__main__':main()
