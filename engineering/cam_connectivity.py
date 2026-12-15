"""Recover bare-board connectivity from Gerber copper and Excellon plated drills.

No net labels from Gerber are used to join copper. IPC-D-356 is only the expected
endpoint list. Geometry approximation is bounded; this is not a factory e-test.
"""
import argparse
from collections import defaultdict
from copy import copy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile
from gerbonara import GerberFile, ExcellonFile
from gerbonara.ipc356 import Netlist
from gerbonara.utils import MM
from shapely import GeometryCollection, Point, Polygon, STRtree, make_valid, unary_union
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
CHORD_ERROR=.00025
CONTACT_TOLERANCE=.001
IPC_POSITION_TOLERANCE=.003

def compose(primitives):
    result=GeometryCollection();pending=[];polarity=True
    def flush():
        nonlocal result,pending
        if pending:
            shape=unary_union(pending)
            result=result.union(shape) if polarity else result.difference(shape)
            pending=[]
    for p in primitives:
        poly=p.to_arc_poly().approximate_arcs(max_error=CHORD_ERROR)
        if len(poly.outline)<3:continue
        shape=make_valid(Polygon(poly.outline))
        if p.polarity_dark!=polarity:flush();polarity=p.polarity_dark
        pending.append(shape)
    flush();return result

def copper_geometry(gerber):
    result=GeometryCollection();pending=[];polarity=True
    def flush():
        nonlocal result,pending
        if pending:
            shape=unary_union(pending)
            result=result.union(shape) if polarity else result.difference(shape)
            pending=[]
    for original in gerber.objects:
        obj=copy(original);obj.polarity_dark=True
        shape=compose(obj.to_primitives(unit=MM))
        if original.polarity_dark!=polarity:flush();polarity=original.polarity_dark
        pending.append(shape)
    flush()
    # Only sub-micron polygon approximation gaps are closed. The tolerance is
    # recorded and regression tests distinguish close-but-separate conductors.
    return result.buffer(CONTACT_TOLERANCE/2,quad_segs=16)

class Connectivity:
    def __init__(self,layers,holes):
        self.pieces=[];self.layer_ids={};self.trees={}
        for layer,geometry in layers.items():
            pieces=list(geometry.geoms) if geometry.geom_type=='MultiPolygon' else [geometry]
            pieces=[p for p in pieces if not p.is_empty]
            self.layer_ids[layer]=list(range(len(self.pieces),len(self.pieces)+len(pieces)))
            self.pieces.extend(pieces);self.trees[layer]=STRtree(pieces)
        self.parent=list(range(len(self.pieces)))
        self.missing_barrels=[]
        for x,y,diameter in holes:
            # The disk covers the annulus if a Gerber aperture omits the centre.
            probe=Point(x,y).buffer(diameter/2+.004)
            hits=[self.hits(layer,probe) for layer in sorted(layers)]
            if any(not h for h in hits):self.missing_barrels.append([x,y,diameter])
            all_hits=[i for h in hits for i in h]
            for other in all_hits[1:]:self.join(all_hits[0],other)
    def find(self,i):
        while self.parent[i]!=i:
            self.parent[i]=self.parent[self.parent[i]];i=self.parent[i]
        return i
    def join(self,a,b):self.parent[self.find(b)]=self.find(a)
    def hits(self,layer,shape):
        return [self.layer_ids[layer][int(i)] for i in self.trees[layer].query(shape,predicate='intersects')]
    def endpoint(self,x,y,layers,hole=0):
        probe=Point(x,y).buffer(max(IPC_POSITION_TOLERANCE,hole/2+.004) if hole else IPC_POSITION_TOLERANCE)
        return sorted({self.find(i) for layer in layers for i in self.hits(layer,probe)})

def compare(graph,records,ties=()):
    aliases={}
    for group in ties:
        merged=set(group)
        for net in group:merged.update(aliases.get(net,{net}))
        for net in merged:aliases[net]=merged
    nets=defaultdict(set);islands=defaultdict(set);missing=[];ambiguous=[];locations={}
    for label,net,x,y,layers,hole in records:
        roots=graph.endpoint(x,y,layers,hole)
        locations[label]={'net':net,'at_mm':[x,y],'copper_components':roots}
        if not roots:missing.append(label)
        elif len(roots)!=1:ambiguous.append(label)
        canonical=' + '.join(sorted(aliases.get(net,{net})))
        for root in roots:nets[canonical].add(root);islands[root].add(canonical)
    return {'missing_endpoints':missing,'ambiguous_endpoints':ambiguous,
        'opens':{n:sorted(c) for n,c in nets.items() if len(c)>1},
        'shorts':{str(i):sorted(n) for i,n in islands.items() if len(n)>1},'endpoints':locations}

def load_inputs(cli):
    path=ROOT/'gerber/543xVL-007.d356'
    subprocess.run([str(cli),'pcb','export','ipcd356','--output',str(path),str(ROOT/'kicad/GD5434.kicad_pcb')],check=True,capture_output=True)
    ipc=Netlist.open(path);board=json.loads((ROOT/'assembly/board-data.json').read_text(encoding='utf8'))
    lookup={(ref,p['number']):p['net'] for ref,f in board['footprints'].items() for p in f['pads'] if p['number']}
    aliases={};records=[]
    for i,r in enumerate(ipc.test_records):
        if r.is_via:continue
        key=(r.ref_des,str(r.pin));net=lookup.get(key)
        if net is None:raise ValueError('IPC endpoint not found in PCB: '+str(key))
        if not net:net='UNASSIGNED:'+r.ref_des+':'+str(r.pin)
        if r.net_name:
            previous=aliases.setdefault(r.net_name,net)
            if previous!=net:raise ValueError('IPC truncated net-name collision: '+r.net_name)
        records.append((f'{r.ref_des}.{r.pin}#{i}',net,MM(r.x,r.unit),MM(r.y,r.unit),[1,2] if r.access_layer==0 else [r.access_layer],MM(r.hole_dia,r.unit) if r.hole_dia else 0))
    archives={}
    for variant in ['DW','NS']:
        with ZipFile(ROOT/f'gerber/543xVL-007-U7-{variant}.zip') as z:
            archives[variant]={name:z.read(name) for name in ['GD5434-F_Cu.gtl','GD5434-B_Cu.gbl','GD5434-PTH.drl','GD5434-NPTH.drl']}
    # Compare parsed/normalised source bytes before sharing the expensive graph.
    def normalized(b):return b'\n'.join(l for l in b.splitlines() if not any(x in l for x in [b'CreationDate',b'Created by KiCad',b'DRILL file']))
    if any(normalized(archives['DW'][n])!=normalized(archives['NS'][n]) for n in archives['DW']):raise ValueError('DW/NS copper or drills differ')
    a=archives['DW'];layers={i:copper_geometry(GerberFile.from_string(a[n].decode())) for i,n in [(1,'GD5434-F_Cu.gtl'),(2,'GD5434-B_Cu.gbl')]}
    drills=ExcellonFile.from_string(a['GD5434-PTH.drl'].decode())
    npth=ExcellonFile.from_string(a['GD5434-NPTH.drl'].decode())
    if npth.objects:raise ValueError('This revision expects no NPTH; re-audit hole subtraction')
    holes=[(MM(o.x,o.unit),MM(o.y,o.unit),MM(o.tool.diameter,o.tool.unit)) for o in drills.objects]
    from engineering.sexpr import read,items,value,one
    pcb=read((ROOT/'kicad/GD5434.kicad_pcb').read_text(encoding='utf8'))
    ties=[];tie_details=[]
    for fp in items(pcb,'footprint'):
        ref=next(p[2] for p in items(fp,'property') if p[1]=='Reference')
        for groups in items(fp,'net_tie_pad_groups'):
            for group in groups[1:]:
                pins=[p.strip() for p in group.split(',')]
                nets=[lookup[(ref,p)] for p in pins]
                ties.append(nets);tie_details.append({'reference':ref,'pins':pins,'nets':nets})
    return ipc,records,layers,holes,ties,tie_details,archives

def build(cli):
    ipc,records,layers,holes,ties,tie_details,archives=load_inputs(cli)
    graph=Connectivity(layers,holes);result=compare(graph,records,ties)
    result.update(format='543xvl-cam-connectivity-1',revision='007',physical_hardware_tested=False,
        scope='Bare copper, including DNP lands. Explicit KiCad net ties are collapsed; additional bridges within a tied net group cannot be distinguished. No component-internal connections; not factory e-test or clearance sign-off.',
        declared_net_ties=tie_details,
        chord_error_mm=CHORD_ERROR,contact_tolerance_mm=CONTACT_TOLERANCE,ipc_position_tolerance_mm=IPC_POSITION_TOLERANCE,
        plated_holes=len(holes),missing_barrels=graph.missing_barrels,net_count=len({r[1] for r in records}),
        copper_pieces=len(graph.pieces),ipc_records=len(ipc.test_records),checked_component_endpoints=len(records),
        source_sha256={n:sha256((ROOT/n).read_bytes()).hexdigest() for n in ['kicad/GD5434.kicad_pcb','gerber/543xVL-007.d356','assembly/board-data.json']},
        archive_sha256={v:sha256((ROOT/f'gerber/543xVL-007-U7-{v}.zip').read_bytes()).hexdigest() for v in archives})
    result['status']='PASS' if not any(result[k] for k in ['missing_endpoints','ambiguous_endpoints','opens','shorts','missing_barrels']) else 'FAIL'
    (ROOT/'engineering/cam-connectivity.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print({k:v for k,v in result.items() if k!='endpoints'})
    if result['status']!='PASS':raise SystemExit(1)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cli',default=shutil.which('kicad-cli') or 'C:/Program Files/KiCad/9.0/bin/kicad-cli.exe');a=p.parse_args();build(a.cli)
