"""Inventory critical routed copper. Network totals are NOT source-to-load delays."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import re
from shapely import LineString, unary_union
ROOT=Path(__file__).resolve().parents[1]

def net_metrics(tracks,vias):
    branches=0
    for side in ['F','B']:
        lines=[LineString([t['start'],t['end']]) for t in tracks if t['side']==side]
        if not lines:continue
        merged=unary_union(lines)
        segments=list(merged.geoms) if hasattr(merged,'geoms') else [merged]
        degree=Counter(tuple(round(x,6) for x in point) for line in segments for point in [line.coords[0],line.coords[-1]])
        branches+=sum(v>2 for v in degree.values())
    return {'network_track_mm':round(sum(math.dist(t['start'],t['end']) for t in tracks),3),
        'front_mm':round(sum(math.dist(t['start'],t['end']) for t in tracks if t['side']=='F'),3),
        'back_mm':round(sum(math.dist(t['start'],t['end']) for t in tracks if t['side']=='B'),3),
        'segments':len(tracks),'vias':len(vias),'centreline_branch_junctions':branches,
        'min_track_width_mm':min((t['width'] for t in tracks),default=None)}

def build():
    b=json.loads((ROOT/'assembly/board-data.json').read_text(encoding='utf8'))
    s=json.loads((ROOT/'engineering/schematic-data.json').read_text(encoding='utf8'))
    e=json.loads((ROOT/'engineering/electrical.json').read_text(encoding='utf8'))
    memory={n for values in e['memory_pin_loads'].values() for r in values for n in r['nets']}
    selected=set(memory)
    for net,pins in s['nets'].items():
        if net in ['GND','VDD','+5V','/GNDA']:continue
        if any(p['ref'] in ['U8','U8A1'] for p in pins) or re.search(r'CLK|CLOCK|OSC|EROM',net,re.I):selected.add(net)
    rows=[]
    for net in sorted(selected):
        tracks=[t for t in b['copper']['tracks'] if t['net']==net]
        vias=[v for v in b['copper']['vias'] if v['net']==net]
        rows.append({'net':net,'group':'DRAM' if net in memory else 'ROM / clock',
            **net_metrics(tracks,vias),'endpoints':s['nets'].get(net,[]),
            'includes_unpopulated_lands':True})
    result={'format':'543xvl-routing-1','revision':'007','status':'GEOMETRY_INVENTORY',
        'physical_hardware_tested':False,'rows':rows,'memory_pin_loads':e['memory_pin_loads'],
        'method':'Sum of KiCad track centreline lengths per net, including all branches and DNP lands. Same-layer centreline intersections are noded before branch counting. Vias are counted separately. Pads, via barrel lengths, zones and component bodies are excluded. These are network totals, not point-to-point paths, stub lengths, skew or propagation delays.',
        'limitations':['No impedance, crosstalk or signal-integrity approval without stackup/driver models/measurements.','Pin capacitance is from the Samsung datasheet; remaining budget is not a measured PCB capacitance.','Configuration-specific RAS straps and receiver loads are reported separately for each GPU.'],
        'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in ['engineering/routing.py','assembly/board-data.json','engineering/schematic-data.json','engineering/electrical.json']}}
    (ROOT/'engineering/routing.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print('Critical networks:',len(rows),'track total mm:',round(sum(r['network_track_mm'] for r in rows),3))
    return result
if __name__=='__main__':build()
