"""Shortest copper-centreline paths, through the fitted series resistors, per receiver.

Millimetres exclude component interiors and vertical via barrels. Pad contacts are
zero-cost links, not a shortcut between arbitrary points of the same net.
"""
from collections import defaultdict
from hashlib import sha256
import heapq
import itertools
import json
from pathlib import Path
from shapely.geometry import LineString, Point, box
from shapely.affinity import rotate, translate
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parents[1]

def pad_shape(p):
    w,h=p['size']; x,y=p['at']
    # Conservative inscribed rectangle for rounded/oval pads, actual rectangle
    # for rectangular pads. Endpoints in the rounded corner are not inferred.
    if p['shape'] in (0,1):
        g=Point(0,0).buffer(1,quad_segs=24)
        from shapely.affinity import scale
        g=scale(g,w/2,h/2)
    else:
        inset=min(w,h)*.25 if p['shape']==4 else 0
        g=box(-w/2+inset,-h/2,w/2-inset,h/2).union(box(-w/2,-h/2+inset,w/2,h/2-inset))
    return translate(rotate(g,-p['angle'],origin=(0,0)),x,y).buffer(.001)

def graph_for(board,nets,bridges):
    graph=defaultdict(list); edges=[]
    def add(a,b,length,kind,**extra):
        i=len(edges); edges.append(dict(a=a,b=b,mm=length,kind=kind,**extra))
        graph[a].append((b,length,i));graph[b].append((a,length,i))
    def node(n,s,xy):return (n,s,round(xy[0],6),round(xy[1],6))
    for net in sorted(nets):
        pads=[(ref,p) for ref,f in board['footprints'].items() for p in f['pads'] if p['net']==net]
        vias=[v for v in board['copper']['vias'] if v['net']==net]
        for side in ['F','B']:
            tracks=[t for t in board['copper']['tracks'] if t['net']==net and t['side']==side]
            if not tracks:continue
            source_lines=[LineString([t['start'],t['end']]) for t in tracks]
            joins=[]
            # KiCad routes may meet by copper-width overlap without intersecting
            # centrelines (e.g. the RAS1 junction). Retain the short join explicitly.
            for i,t in enumerate(tracks):
                for xy in [t['start'],t['end']]:
                    p=Point(xy)
                    for j,line in enumerate(source_lines):
                        if i==j:continue
                        distance=line.distance(p)
                        if .000001<distance<(t['width']+tracks[j]['width'])/2-.000001:
                            q=line.interpolate(line.project(p));joins.append(LineString([p,q]))
            lines=unary_union(source_lines+joins)
            lines=list(lines.geoms) if hasattr(lines,'geoms') else [lines]
            contacts=[]
            for ref,p in pads:
                if p['through'] or board['footprints'][ref]['side']==side:
                    contacts.append((('pad',ref,p['number']),Point(p['at']),pad_shape(p)))
            for v in vias:
                contacts.append((('via',net,*v['at']),Point(v['at']),Point(v['at']).buffer(v['size']/2)))
            for line in lines:
                # unary_union splits intersections; retain intermediate vertices.
                cuts={0.0:node(net,side,line.coords[0]),line.length:node(net,side,line.coords[-1])}
                for xy in line.coords[1:-1]:cuts[line.project(Point(xy))]=node(net,side,xy)
                for pin,centre,shape in contacts:
                    if not line.intersects(shape):continue
                    distance=line.project(centre);p=line.interpolate(distance)
                    if not shape.covers(p):continue
                    q=node(net,side,p.coords[0]);cuts[distance]=q
                    add(pin,q,0,'contact')
                ordered=sorted(cuts.items())
                for (d,a),(e,b) in zip(ordered,ordered[1:]):
                    if e>d:add(a,b,e-d,'track',side=side,net=net,start=list(a[-2:]),end=list(b[-2:]))
    for ref,a,b in bridges:
        if ('pad',ref,a) in graph and ('pad',ref,b) in graph:add(('pad',ref,a),('pad',ref,b),0,'series',ref=ref)
    return graph,edges

def shortest(graph,start,end):
    seq=itertools.count();queue=[(0,next(seq),start)];dist={start:0};parent={}
    while queue:
        d,_,a=heapq.heappop(queue)
        if d!=dist[a]:continue
        if a==end:
            ids=[]
            while a!=start:a,i=parent[a];ids.append(i)
            return d,list(reversed(ids))
        for b,w,i in graph[a]:
            nd=d+w
            if nd<dist.get(b,float('inf')):
                dist[b]=nd;parent[b]=(a,i);heapq.heappush(queue,(nd,next(seq),b))
    raise ValueError('No copper path: '+str((start,end)))

def build():
    board=json.loads((ROOT/'assembly/board-data.json').read_text())
    loads=json.loads((ROOT/'engineering/electrical.json').read_text())['memory_pin_loads']
    report={'format':'543xvl-memory-paths-1','revision':'007','physical_hardware_tested':False,
      'method':'Shortest noded copper centreline path, including short connectors where track widths overlap. Pad/via contacts and component interiors have zero length. Track portions inside pads are included. Via barrels, component propagation and off-path branches are excluded. Zones are not used. This is a geometrical estimate, not signal-integrity or timing qualification.',
      'coordinate_tolerance_mm':.001,'source_sha256':{},'gpus':{},'bounds':board['bounds']}
    for name in ['assembly/board-data.json','engineering/electrical.json','engineering/memory_paths.py']:
        report['source_sha256'][name]=sha256((ROOT/name).read_bytes()).hexdigest()
    for gpu,signals in loads.items():
        bridges=[(f'R{i}','1','2') for i in range(6,14)]+[(r,str(i),str(9-i)) for r in ['RN1','RN2','RN3'] for i in range(1,5)]+[('RAS1' if gpu=='5434' else 'RAS0','1','2')]
        rows=[]
        for signal in signals:
            if not signal['dram_pins']:continue
            graph,edges=graph_for(board,set(signal['nets']),bridges)
            paths=[]
            for pin in signal['dram_pins']:
                length,ids=shortest(graph,('pad','U1',signal['gpu_pin']),('pad',pin['ref'],pin['pin']))
                chosen=[edges[i] for i in ids]
                vias=defaultdict(set)
                for e in chosen:
                    if e['kind']=='contact':
                        for k,other in [('a','b'),('b','a')]:
                            if e[k][0]=='via':vias[e[k]].add(e[other][1])
                paths.append({'receiver':pin,'length_mm':round(length,4),'via_count':sum(len(sides)>1 for sides in vias.values()),'via_lands_touched':len(vias),
                    'series':sorted({e['ref'] for e in chosen if e['kind']=='series'}),
                    'segments':[{k:e[k] for k in ['side','net','start','end']} for e in chosen if e['kind']=='track']})
            lengths=[p['length_mm'] for p in paths]
            unique_tracks={tuple(sorted((e['a'],e['b']))):e['mm'] for e in edges if e['kind']=='track'}
            rows.append({'signal':signal['signal'],'gpu_pin':signal['gpu_pin'],'nets':signal['nets'],'paths':paths,
                'receiver_spread_mm':round(max(lengths)-min(lengths),4),'network_mm':round(sum(unique_tracks.values()),4),
                'branch_junctions':sum(len({b for b,w,i in neighbours if edges[i]['kind']=='track'})>2 for neighbours in graph.values())})
        report['gpus'][gpu]=rows
    (ROOT/'engineering/memory-paths.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
    print('PASS: '+', '.join(g+': '+str(sum(len(r['paths']) for r in rows))+' receiver paths' for g,rows in report['gpus'].items()))
    return report

if __name__=='__main__':build()
