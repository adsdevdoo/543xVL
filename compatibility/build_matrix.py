"""Publish reviewed physical-board evidence as a compatibility matrix; never invent test rows."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'testing'))
from passport import validate


def record(path):
    p=validate(json.loads(path.read_text(encoding='utf8')),path.parent)
    if p['qualification']!='REVIEWED':raise ValueError('Review the passport before publishing: '+str(path))
    needed=['gpu_marking','dram_markings','motherboard','motherboard_bios','cpu','vlb_clock_mhz','wait_states','display']
    if not all(str(p['hardware'].get(k,'')).strip() for k in needed):raise ValueError('Incomplete test system identity')
    hw=[d for d in p['diagnostics'] if d['environment']=='hardware']
    if not hw:raise ValueError('No physical-board DOS evidence; emulator-only records are not compatibility results')
    if not all(len(p['rom_banks_sha256'][str(d['bank'])])==64 and all(c in '0123456789abcdefABCDEF' for c in p['rom_banks_sha256'][str(d['bank'])]) for d in hw):
        raise ValueError('Record the programmed ROM hash for each tested bank')
    failed=any(c['status']=='FAIL' for c in p['checks']) or any(d['report']['summary']['exit_code'] in [1,3] for d in hw)
    incomplete=any(c['status']=='SKIP' for c in p['checks']) or any(d['report']['summary']['exit_code']!=0 for d in hw)
    status='REPORTED_FAILURE' if failed else 'REVIEWED_WITH_LIMITATIONS' if incomplete else 'REPORTED_PASS'
    return {'board_id':p['board_id'],'revision':p['revision'],'date':p['date'],'status':status,
            'hardware':{k:p['hardware'][k] for k in needed},'configuration':p['configuration'],
            'jumpers':p['jumpers'],'rom_banks_sha256':p['rom_banks_sha256'],
            'checks':{c['id']:c['status'] for c in p['checks']},'conclusion':p['review_notes'],
            'evidence':{'passport_sha256':sha256(path.read_bytes()).hexdigest(),
                        'logs':[{'sha256':d['sha256'],'bank':d['bank'],'summary':d['report']['summary']} for d in hw]},
            'scope':'Reported result for this card and exact settings, not qualification of every donor of this model.'}


def build(paths,output):
    rows=[record(Path(p)) for p in paths]
    ids=[r['board_id'] for r in rows]
    if len(ids)!=len(set(ids)):raise ValueError('Duplicate board IDs; use distinct IDs for separate configurations/test sessions')
    data={'format':'543xvl-compatibility-1','records':rows,'notice':'No physical results have been fabricated. Empty means untested, not incompatible.'}
    output.mkdir(parents=True,exist_ok=True)
    (output/'records.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    template=(ROOT/'compatibility/template.html').read_text(encoding='utf8')
    (output/'index.html').write_text(template.replace('__DATA__',json.dumps(data,ensure_ascii=False).replace('<','\\u003c')),encoding='utf8',newline='\n')
    return data


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--passport',type=Path,action='append',default=[]);p.add_argument('--output',type=Path,default=ROOT/'compatibility')
    a=p.parse_args();result=build(a.passport,a.output);print('Reviewed physical compatibility records:',len(result['records']))
