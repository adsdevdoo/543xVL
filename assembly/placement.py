"""Variant-specific coordinates; one placement per physical footprint, no DNP."""
import csv
import io
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def select(result,data):
    rows=[];manual=[];excluded=[];seen=set()
    socket=any(r['id']=='U8_socket' and r['qty'] for r in result['rows'])
    for r in result['rows']:
        if not r['qty']:continue
        ref=r['ref']
        if socket and r['id'] in ['U8_EPROM','U8_FLASH']:manual.append(r['id']);continue
        if not ref or ref not in data['rows']:excluded.append(r['id']);continue
        if ref in seen:raise ValueError('Multiple placements on '+ref)
        seen.add(ref);rows.append({'ref':ref,'id':r['id'],'mpn':r['mpn'],'package':r['package'],**data['rows'][ref]})
    return {'format':'543xvl-population-placement-1','configuration':result['configuration'],
      'convention':data['convention'],'status':data['status'],'origin_board_mm':data['origin_board_mm'],
      'rows':sorted(rows,key=lambda r:r['ref']),'manual_insert':manual,'non_placement_items':excluded,
      'source_sha256':data['source_sha256']}

def csv_text(rows,smd_only=False):
    out=io.StringIO(newline='');w=csv.writer(out,lineterminator='\n')
    w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation','MPN','Mount','BOM ID'])
    for r in rows:
        if smd_only and r['mount']!='SMD':continue
        w.writerow([r['ref'],f"{r['x_mm']:.6f}mm",f"{r['y_mm']:.6f}mm",r['side'],f"{r['rotation_deg']:.6f}",r['mpn'],r['mount'],r['id']])
    return out.getvalue()

def files(result):
    data=json.loads((ROOT/'assembly/placement-data.json').read_text());r=select(result,data)
    return {'assembly-coordinates.csv':csv_text(r['rows']).encode(),
      'cpl-smd.csv':csv_text(r['rows'],True).encode(),
      'placement.json':(json.dumps(r,indent=2,ensure_ascii=False)+'\n').encode()}
