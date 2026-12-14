"""Generate a revision 006 purchasing BOM and complete fit/DNP manifest. Python 3.10+, stdlib only."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SPEC=json.loads((HERE/'variants.json').read_text(encoding='utf8'))

def source_parts():
    with (ROOT/'gerber/543xVL-006.csv').open(encoding='utf8',newline='') as f:
        raw=list(csv.reader(f))
    start=next(i for i,r in enumerate(raw) if r and r[0]=='Item')
    docs={r['reference']:r['documents'] for r in json.loads((ROOT/'datasheets/bom-index.json').read_text(encoding='utf8'))}
    result=[]
    for r in raw[start+1:]:
        if not r:continue
        assert len(r)==8,r
        ref=r[2]
        result.append(dict(id=ref,ref=SPEC['mapping'].get(ref,ref),qty=int(r[1]),value=r[3],package=r[5],mpn=r[6],note=r[7],documents=docs.get(ref,[])))
    assert len({r['id'] for r in result})==len(result)
    return result

def normalize(options):
    if set(options)-set(SPEC['defaults']):raise ValueError('Unknown configuration option')
    c=SPEC['defaults']|options
    for key,choices in SPEC['choices'].items():
        if c[key] not in choices:raise ValueError(f'Invalid {key}: {c[key]}')
    for key in ['socket','dual_bios','feature','eeprom','led']:
        if not isinstance(c[key],bool):raise ValueError(f'{key} must be a boolean')
    if type(c['boards']) is not int or not 1<=c['boards']<=1000:raise ValueError('Boards must be an integer from 1 to 1000')
    if c['dual_bios'] and c['rom']!='flash':raise ValueError('Two BIOS banks require the Flash DIP option')
    if c['rom']=='flash' and not c['socket']:raise ValueError('Flash requires the DIP socket for off-board programming')
    if c['rom']=='plcc':c['socket']=False
    c['gpu_mpn']=str(c['gpu_mpn']).strip().upper()
    if not c['gpu_mpn'] and c['gpu']=='5434':c['gpu_mpn']='CL-GD5434-QC-F'
    if not re.fullmatch(r'CL-GD'+c['gpu']+r'-QC-[A-Z0-9]+',c['gpu_mpn']):
        raise ValueError('Enter the full matching QC donor marking, e.g. CL-GD5434-QC-F; do not guess the silicon revision')
    return c

def generate(options,parts=None):
    c=normalize(options)
    rows=[dict(r) for r in (parts if parts is not None else source_parts())]
    byid={r['id']:r for r in rows}
    for rule in SPEC['rules']:
        if all(c[key] in value if isinstance(value,list) else c[key]==value for key,value in rule['when'].items()):
            for ref,patch in rule['set'].items():byid[ref].update(patch)
    byid['U1'].update(value='Cirrus Logic GD'+c['gpu'],mpn=c['gpu_mpn'],note='208-pin QC donor/NOS; verify the full marking and condition. Selection does not establish bench compatibility.')
    for ref in ['U2','U3','U4','U5']:
        byid[ref].update(SPEC['dram_options'][c['dram']])
    for r in rows:r['total']=r['qty']*c['boards']
    assert sum(byid[r]['qty'] for r in ['U8_EPROM','U8A1_EPROM','U8_FLASH'])==1
    assert byid['RAS0']['qty']+byid['RAS1']['qty']==1
    return {'revision':SPEC['revision'],'configuration':c,'rows':rows,'gerber':f'543xVL-006-U7-{c["u7"].upper()}.zip',
            'notice':'Prototype, not hardware-qualified. Shunts: five general strap spares, plus one for a JP4 bank-selector population; fit according to the assembly instructions. Flash programming is off-board; no DOS flashing or automatic PCI/VLB BIOS selection.'}

def purchase_rows(result):
    groups={}
    for r in result['rows']:
        if not r['qty']:continue
        key=(r['mpn'],r['package'])
        if key not in groups:groups[key]={'mpn':r['mpn'],'package':r['package'],'qty':0,'total':0,'ids':[],'notes':[]}
        g=groups[key];g['qty']+=r['qty'];g['total']+=r['total'];g['ids'].append(r['id'])
        if r['note'] and r['note'] not in g['notes']:g['notes'].append(r['note'])
    return list(groups.values())

def csv_text(result,grouped=False):
    stream=io.StringIO(newline='');writer=csv.writer(stream,lineterminator='\n')
    if grouped:
        writer.writerow(['Manufacturer part number','Package','Qty per board','Total qty','Reference(s)','Notes'])
        for r in purchase_rows(result):writer.writerow([r['mpn'],r['package'],r['qty'],r['total'],' '.join(r['ids']),' | '.join(r['notes'])])
    else:
        writer.writerow(['Reference','PCB reference','Qty per board','Total qty','Value','Package','Manufacturer part number','Assembly note'])
        for r in result['rows']:writer.writerow([r['id'],r['ref'] or '',r['qty'],r['total'],r['value'],r['package'],r['mpn'],r['note']])
    return stream.getvalue()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key,choices in SPEC['choices'].items():p.add_argument('--'+key.replace('_','-'),choices=choices,default=SPEC['defaults'][key])
    p.add_argument('--gpu-mpn',default='',help='Actual full donor marking; required for GD5430/GD5440')
    p.add_argument('--boards',type=int,default=1)
    for key in ['socket','dual_bios','feature','eeprom','led']:
        p.add_argument('--'+key.replace('_','-'),action=argparse.BooleanOptionalAction,default=SPEC['defaults'][key])
    p.add_argument('--output',type=Path,required=True,help='Destination directory; filenames are overwritten on rerun')
    args=p.parse_args();options=vars(args).copy();output=options.pop('output')
    try:result=generate(options)
    except ValueError as e:p.error(str(e))
    output.mkdir(parents=True,exist_ok=True)
    (output/'population.csv').write_text(csv_text(result),encoding='utf-8-sig',newline='')
    (output/'purchase.csv').write_text(csv_text(result,True),encoding='utf-8-sig',newline='')
    result['source_bom_sha256']=sha256((ROOT/'gerber/543xVL-006.csv').read_bytes()).hexdigest()
    (output/'configuration.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(f'{len(purchase_rows(result))} purchase groups; {sum(r["total"] for r in result["rows"])} items including accessories; {result["gerber"]}')

if __name__=='__main__':main()
