"""Export the native schematic SVG and exact KiCad XML netlist for cross-probing."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from sexpr import read,items,one,value
ROOT=Path(__file__).resolve().parents[1]

def build(cli):
    source=ROOT/'kicad/GD5434.kicad_sch';sch=read(source.read_text(encoding='utf8'))
    libs={x[1]:x for x in items(one(sch,'lib_symbols'),'symbol')}
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        subprocess.run([str(cli),'sch','export','netlist','--format','kicadxml','-o',str(folder/'net.xml'),str(source)],check=True,capture_output=True)
        subprocess.run([str(cli),'sch','export','svg','--exclude-drawing-sheet','--no-background-color','-o',str(folder),str(source)],check=True,capture_output=True)
        xml=ET.parse(folder/'net.xml');svg=next(folder.glob('*.svg')).read_text(encoding='utf8')
    nets={};pins={}
    for net in xml.findall('.//nets/net'):
        name=net.attrib['name'];nodes=[]
        for n in net.findall('node'):
            item={'ref':n.attrib['ref'],'pin':n.attrib['pin'],'function':n.attrib.get('pinfunction',''),'type':n.attrib.get('pintype','')}
            nodes.append(item);pins[(item['ref'],item['pin'])]=name
        nets[name]=nodes
    symbols=[]
    for s in items(sch,'symbol'):
        props={x[1]:x[2] for x in items(s,'property')};ref=props.get('Reference','')
        if not ref or ref.startswith('#'):continue
        lib=libs[value(s,'lib_id')];unit=value(s,'unit',1);at=one(s,'at')[1:];angle=math.radians(at[2]);mirror=value(s,'mirror','')
        def transform(x,y):
            # KiCad symbol-local Y points up; sheet Y points down.
            if mirror=='x':y=-y
            if mirror=='y':x=-x
            return [round(at[0]+x*math.cos(angle)-y*math.sin(angle),6),round(at[1]-x*math.sin(angle)-y*math.cos(angle),6)]
        found=[];outline=[]
        for sub in items(lib,'symbol'):
            bits=sub[1].rsplit('_',2)
            if len(bits)<3 or int(bits[-2]) not in [0,unit] or int(bits[-1]) not in [0,value(s,'convert',1)]:continue
            for p in items(sub,'pin'):
                xy=one(p,'at')[1:3];num=value(p,'number');point=transform(*xy)
                found.append({'number':str(num),'name':value(p,'name'),'net':pins.get((ref,str(num)),''),'at':point});outline.append(point)
            for rect in items(sub,'rectangle'):
                a=one(rect,'start')[1:3];b=one(rect,'end')[1:3]
                outline.extend(transform(x,y) for x in [a[0],b[0]] for y in [a[1],b[1]])
            for line in items(sub,'polyline'):
                outline.extend(transform(*p[1:3]) for p in items(one(line,'pts',[]),'xy'))
        if not outline:outline=[[at[0]-2,at[1]-2],[at[0]+2,at[1]+2]]
        xs=[p[0] for p in outline];ys=[p[1] for p in outline]
        symbols.append({'ref':ref,'unit':unit,'value':props.get('Value',''),'at':at,'box':[min(xs)-1,min(ys)-1,max(xs)-min(xs)+2,max(ys)-min(ys)+2],'pins':found})
    wires=[[[round(float(v),6) for v in p[1:3]] for p in items(one(w,'pts'),'xy')] for w in items(sch,'wire')]
    anchors={}
    for s in symbols:
        for p in s['pins']:
            if p['net']:anchors.setdefault(tuple(p['at']),set()).add(p['net'])
    points=set(anchors)
    for w in wires:points.update(map(tuple,w))
    points.update(tuple(one(j,'at')[1:3]) for j in items(sch,'junction'))
    graph={p:set() for p in points};wire_points=[]
    for a,b in wires:
        on=[p for p in points if abs((p[0]-a[0])*(b[1]-a[1])-(p[1]-a[1])*(b[0]-a[0]))<1e-5 and min(a[0],b[0])-1e-6<=p[0]<=max(a[0],b[0])+1e-6 and min(a[1],b[1])-1e-6<=p[1]<=max(a[1],b[1])+1e-6]
        wire_points.append(on)
        for p in on:graph[p].update(on)
    assigned={}
    for p in points:
        if p in assigned:continue
        todo=[p];group=set();names=set()
        while todo:
            q=todo.pop()
            if q in group:continue
            group.add(q);names.update(anchors.get(q,[]));todo.extend(graph[q]-group)
        if len(names)>1:raise ValueError('Conflicting pin transforms/wire connectivity: '+str([(s['ref'],p) for s in symbols for p in s['pins'] if tuple(p['at']) in group]))
        name=next(iter(names),'')
        assigned.update({q:name for q in group})
    data={'format':'543xvl-schematic-1','revision':'006','source_sha256':sha256(source.read_bytes()).hexdigest(),'symbols':symbols,'nets':nets,
          'wires':[{'points':w,'net':assigned[ps[0]] if ps else ''} for w,ps in zip(wires,wire_points)]}
    out=ROOT/'engineering';(out/'schematic-data.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    (out/'schematic.svg').write_text(svg,encoding='utf8',newline='\n')
    print('Exported',len(symbols),'symbol units and',len(nets),'native KiCad nets')
    return data
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cli',default=shutil.which('kicad-cli') or 'C:/Program Files/KiCad/9.0/bin/kicad-cli.exe');a=p.parse_args();build(a.cli)
