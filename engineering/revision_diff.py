"""Compare two Git revisions without checkout, render layer overlays and verify plotted Gerber geometry.

Only repository data is read from historical commits; no historical code is executed.
KiCad 9 shared DW/NS U7 paste construction is supported for PCB revisions 004/005/006/007.
"""
import argparse
import base64
from collections import Counter
import csv
from dataclasses import asdict
from hashlib import sha256
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile
from gerbonara import GerberFile,ExcellonFile
from gerbonara.utils import MM
from sexpr import read,items,one,value
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engineering.build_web import page,json_text
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args],stderr=subprocess.PIPE)
def resolve(ref):return git('rev-parse','--verify','--end-of-options',ref+'^{commit}').decode().strip()
def source(commit,path):return (ROOT/path).read_bytes() if commit=='WORKTREE' else git('show',commit+':'+path)
def clean(node,nets):
    if not isinstance(node,list):return node
    if node and node[0] in ['uuid','tstamp','path','sheetname','sheetfile']:return None
    if node and node[0]=='net':return ['net',nets.get(node[1],node[-1])]
    return [v for child in node if (v:=clean(child,nets)) is not None]
def canonical(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def multiset(a,b):
    aa,bb=Counter(map(canonical,a)),Counter(map(canonical,b))
    return {'removed':[json.loads(s) for s in sorted((aa-bb).elements())],'added':[json.loads(s) for s in sorted((bb-aa).elements())]}
def mapping(a,b):
    return {'removed':{k:a[k] for k in sorted(a.keys()-b.keys())},'added':{k:b[k] for k in sorted(b.keys()-a.keys())},'changed':{k:{'before':a[k],'after':b[k]} for k in sorted(a.keys()&b.keys()) if a[k]!=b[k]}}
def snapshot(raw,bom):
    pcb=read(raw.decode('utf8'));nets={n[1]:n[2] for n in items(pcb,'net')};fps={};silk=[];holes=[];groups={}
    def is_silk(x):return value(x,'layer','') in ['F.SilkS','B.SilkS']
    for f in items(pcb,'footprint'):
        props={p[1]:p[2] for p in items(f,'property')};ref=props.get('Reference') or next((p[2] for p in items(f,'fp_text') if p[1]=='reference'),'')
        if ref in fps:raise ValueError('Non-unique footprint reference: '+ref)
        pads=[]
        for p in items(f,'pad'):
            pads.append(clean(p,nets));n=value(p,'net',0)
            if n:groups.setdefault(nets[n],[]).append([ref,p[1]])
            if one(p,'drill'):holes.append({'ref':ref,'pad':p[1],'footprint_at':one(f,'at')[1:],'pad_at':one(p,'at')[1:],'drill':one(p,'drill')[1:],'attribute':p[2]})
        fps[ref]={'library':f[1],'value':props.get('Value',next((p[2] for p in items(f,'fp_text') if p[1]=='value'),'')),'at':one(f,'at')[1:],'layer':value(f,'layer'),'pads':sorted(pads,key=canonical)}
        for x in f[2:]:
            if isinstance(x,list) and is_silk(x):silk.append({'ref':ref,'footprint_at':one(f,'at')[1:],'item':clean(x,nets)})
    for x in pcb:
        if isinstance(x,list) and x and str(x[0]).startswith('gr_') and is_silk(x):silk.append({'ref':'PCB','item':clean(x,nets)})
    rows=list(csv.reader(io.StringIO(bom.decode('utf-8-sig'))));start=next(i for i,r in enumerate(rows) if r and r[0]=='Item');bom_rows={r[2]:r[1:] for r in rows[start+1:] if r}
    return {'revision':value(one(pcb,'title_block',[]),'rev','unknown'),'footprints':fps,'nets':{k:sorted(v) for k,v in groups.items()},'holes':holes,'tracks':[clean(x,nets) for x in pcb if isinstance(x,list) and x and x[0] in ['segment','arc','via']],'silkscreen':silk,'zones':[clean(x,nets) for x in items(pcb,'zone')],'bom':bom_rows}
def compare(a,b):
    result={k:mapping(a[k],b[k]) for k in ['footprints','nets','bom']}
    result.update({k:multiset(a[k],b[k]) for k in ['holes','tracks','silkscreen','zones']})
    return result
def rounded(v):
    if isinstance(v,float):return round(v,5)
    if isinstance(v,dict):return {k:rounded(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)):return [rounded(x) for x in v]
    return v
def cam_signature(name,raw):
    parser=ExcellonFile if name.endswith('.drl') else GerberFile
    plot=parser.from_string(raw.decode('utf8'));result=[]
    for obj in plot.objects:
        for primitive in obj.to_primitives(unit=MM):result.append([type(primitive).__name__,rounded(asdict(primitive))])
    return result
def verify_gerber(selected,rebuilt):
    with ZipFile(selected) as a,ZipFile(rebuilt) as b:
        names={n for n in b.namelist() if not n.endswith('.txt')};old={n for n in a.namelist() if not n.endswith(('.txt','.gbrjob'))}
        result={}
        for n in sorted(names|old):
            if n not in names or n not in old:result[n]={'status':'MISSING_LAYER'};continue
            aa,bb=cam_signature(n,a.read(n)),cam_signature(n,b.read(n))
            result[n]={'status':'MATCH' if aa==bb else 'DIFFERENT','selected_primitives':len(aa),'rebuilt_primitives':len(bb),'selected_geometry_sha256':sha256(canonical(aa).encode()).hexdigest(),'rebuilt_geometry_sha256':sha256(canonical(bb).encode()).hexdigest()}
    return {'status':'MATCH' if all(x['status']=='MATCH' for x in result.values()) else 'DIFFERENT','archive_sha256':sha256(Path(selected).read_bytes()).hexdigest(),'rounding_mm':0.00001,'scope':'All plotted Gerber/Excellon primitives including polarity/order; metadata and assembly text excluded. No factory acceptance implied.','layers':result}
def build(before,after,cli,kp,output,gerber=None,package='dw'):
    commits=[ref if ref=='WORKTREE' else resolve(ref) for ref in [before,after]];snapshots=[];plots=[];inputs=[]
    with tempfile.TemporaryDirectory() as temp:
        temp=Path(temp)
        for index,commit in enumerate(commits):
            pcb=source(commit,'kicad/GD5434.kicad_pcb');parsed=read(pcb.decode('utf8'));rev=value(one(parsed,'title_block',[]),'rev')
            if rev not in ['004','005','006','007']:raise ValueError('This exporter supports KiCad 9 revisions 004, 005, 006 and 007')
            bompath='gerber/543xVL-'+rev+'.csv';bom=source(commit,bompath);snapshots.append(snapshot(pcb,bom))
            folder=temp/str(index);folder.mkdir();pcbpath=folder/'GD5434.kicad_pcb';pcbpath.write_bytes(pcb)
            inputs.append({'commit':commit,'source_kind':'working-tree snapshot' if commit=='WORKTREE' else 'immutable Git commit','pcb_sha256':sha256(pcb).hexdigest(),'bom_path':bompath,'bom_sha256':sha256(bom).hexdigest(),'revision':rev})
            layerplots={}
            for layer in ['F.Cu','B.Cu','F.Silkscreen','B.Silkscreen']:
                path=folder/(layer+'.svg');subprocess.run([str(cli),'pcb','export','svg','--mode-single','--layers',layer+',Edge.Cuts','--page-size-mode','1','--exclude-drawing-sheet','--black-and-white','-o',str(path),str(pcbpath)],check=True,capture_output=True)
                svg=path.read_text(encoding='utf8');svg=svg[svg.index('<svg'):];color='#bc3562' if index==0 else '#007e9a';svg=svg.replace('#000000',color);layerplots[layer]='data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()
            plots.append(layerplots)
        selected=temp/'selected.zip'
        if gerber:selected.write_bytes(Path(gerber).read_bytes())
        else:selected.write_bytes(source(commits[1],f'gerber/543xVL-{inputs[1]["revision"]}-U7-{package.upper()}.zip'))
        rebuilt=temp/'rebuilt.zip'
        subprocess.run([str(kp),str(ROOT/'kicad/export_manufacturing.py'),'--source',str(temp/'1/GD5434.kicad_pcb'),'--u7-package',package,'--output',str(rebuilt)],check=True,capture_output=True)
        cam=verify_gerber(selected,rebuilt)
    delta=compare(*snapshots);report={'format':'543xvl-revision-diff-1','before':inputs[0],'after':inputs[1],'differences':delta,'gerber':cam,'notes':'No checkout, source edits or execution of historical code. Values, pad geometry/drills/nets, tracks/vias, silk, zones and BOM compared; UUID-only changes ignored.'}
    output.parent.mkdir(parents=True,exist_ok=True);output.with_suffix('.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    body='''<section><h2>Изменения проекта</h2><p id="identity"></p><p>Розовый — исходная версия, синий — новая. Виды нижних слоёв показаны в координатах платы, без зеркального переворота. Наложение слоёв дополняет точный отчёт; прозрачность не является проверкой зазоров.</p><label for="layer">Слой</label><select id="layer"><option>F.Cu</option><option>B.Cu</option><option>F.Silkscreen</option><option>B.Silkscreen</option></select><label for="opacity">Прозрачность новой версии</label><input id="opacity" type="range" min="0" max="100" value="55"><div class="toolbar"><button id="zoom-in">Увеличить</button><button id="zoom-out">Уменьшить</button><button id="fit">Вся плата</button></div><div style="height:540px;overflow:auto;border:1px solid #cadadd" id="plot"><div style="position:relative;width:100%;min-width:600px" id="canvas"><img id="old" style="display:block;width:100%" alt="Исходный слой"><img id="new" style="position:absolute;inset:0;width:100%;opacity:.55" alt="Новый слой"></div></div></section><section><h2>Численные изменения</h2><div id="summary"></div><button id="download">Скачать полный JSON</button></section><section><h2>Gerber ↔ выбранный исходник</h2><pre id="gerber"></pre><p>Сравниваются все геометрические примитивы слоёв и сверловки после свежего экспорта KiCad 9, с порядком и полярностью. Дата/версия генератора и текстовые инструкции не входят в эту проверку. Для другой пары коммитов запустите <code>python engineering/revision_diff.py --before COMMIT_A --after COMMIT_B</code>; можно передать свой <code>--gerber archive.zip --u7-package ns</code>.</p></section>'''
    data={'report':report,'plots':plots};scripts='<script id="data" type="application/json">'+json_text(data)+'</script><script>'+(ROOT/'engineering/revision-app.js').read_text(encoding='utf8')+'</script>'
    output.write_text(page('Сравнение ревизий',body,scripts),encoding='utf8',newline='\n');print('Revision diff built; Gerber:',cam['status']);return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--before',default='89627fea8d4328da19e83669d5d7555d83299fb0');p.add_argument('--after',default='WORKTREE');p.add_argument('--cli',default=shutil.which('kicad-cli') or 'C:/Program Files/KiCad/9.0/bin/kicad-cli.exe');p.add_argument('--kicad-python',default='C:/Program Files/KiCad/9.0/bin/python.exe' if sys.platform=='win32' else '/usr/bin/python3');p.add_argument('--output',type=Path,default=ROOT/'engineering/revision-diff.html');p.add_argument('--gerber',type=Path);p.add_argument('--u7-package',choices=['dw','ns'],default='dw');a=p.parse_args();r=build(a.before,a.after,a.cli,a.kicad_python,a.output,a.gerber,a.u7_package)
    if r['gerber']['status']!='MATCH':raise SystemExit(1)
