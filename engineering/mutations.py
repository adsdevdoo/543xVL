"""Exercise production-file checkers with isolated, intentionally damaged copies."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile,ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'release'))
from engineering.cam_connectivity import load_inputs,Connectivity,compare,copper_geometry
from gerbonara import GerberFile,ExcellonFile
from gerbonara.utils import MM
from verify_bundle import verify


def checked_drc(cli,fixture):
    p=Path(fixture['pcb']);output=p.with_name('drc.json')
    result=subprocess.run([str(cli),'pcb','drc','--format','json','--severity-all','--exit-code-violations','--output',str(output),str(p)],capture_output=True,text=True)
    if result.returncode not in [0,5]:raise RuntimeError('DRC execution failed: '+result.stderr)
    report=json.loads(output.read_text());violations=[v for k in ['violations','unconnected_items','schematic_parity'] for v in report.get(k,[])]
    kinds=sorted({v['type'] for v in violations})
    expected={'baseline':None,'open_md0':'unconnected_items','short_u7_isa':'shorting_items','missing_md0_via':'unconnected_items'}[fixture['case']]
    if expected is None:
        if result.returncode or violations:raise ValueError('Baseline DRC must pass without any violation: '+str(kinds))
    elif result.returncode!=5 or expected not in kinds:raise ValueError('Expected DRC defect was not detected: '+fixture['case'])
    return {'case':'drc_'+fixture['case'],'expected':expected or 'no violations','detected_types':kinds,
            'violation_count':len(violations),'fixture_sha256':fixture['sha256'],'change':fixture['detail'],'status':'PASS'}


def append_plot(original,commands):
    text=original.decode('ascii')
    if '%FSLAX46Y46*%' not in text or '%MOMM*%' not in text or '%ADD999' in text:raise ValueError('Unexpected manufacturing Gerber format')
    if text.count('M02*')!=1:raise ValueError('Expected exactly one Gerber terminator')
    return text.replace('M02*',commands+'\nM02*').encode('ascii')


def xy(x,y):return f'X{round(x*1000000)}Y{round(y*1000000)}'


def repack(files,target):
    files=dict(files);manifest=json.loads(files['MANIFEST.json'])
    manifest['files']={n:{'sha256':sha256(data).hexdigest(),'bytes':len(data)} for n,data in sorted(files.items()) if n not in ['MANIFEST.json','SHA256SUMS']}
    files['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    files['SHA256SUMS']=''.join(sha256(files[n]).hexdigest()+'  '+n+'\n' for n in sorted(files) if n!='SHA256SUMS').encode()
    with ZipFile(target,'w',ZIP_DEFLATED) as z:
        for n,data in files.items():z.writestr(n,data)


def kit_mutations(output):
    from bundle import build
    baseline=output/'baseline-kit.zip';build({'eeprom':False,'rom':'dip','socket':True},baseline);verify(baseline)
    with ZipFile(baseline) as z:files={n:z.read(n) for n in z.namelist()}
    rows=[]
    modified=dict(files);key='manufacturing/placement/cpl-smd.csv'
    lines=modified[key].decode().splitlines();first=lines[1].split(',');first[1]='999.000000mm';lines[1]=','.join(first)
    modified[key]=('\n'.join(lines)+'\n').encode()
    bad=output/'wrong-cpl-position.zip';repack(modified,bad)
    try:verify(bad)
    except ValueError as e:
        if 'coordinate mismatch' not in str(e):raise
        rows.append({'case':'kit_cpl_wrong_position','expected':'coordinate mismatch','detected':str(e),'hashes_recomputed':True,'status':'PASS'})
    else:raise ValueError('Hash-consistent wrong CPL was accepted')
    modified=dict(files);key='manufacturing/placement/placement.json';p=json.loads(modified[key]);c=json.loads(files['configuration.json'])
    dnp=next(r for r in c['rows'] if r['ref']=='U11')
    if dnp['qty']!=0:raise ValueError('Fixture expects EEPROM omitted')
    coordinates=json.loads(files['assembly/placement-data.json'])
    p['rows'].append({'id':dnp['id'],'ref':'U11','mpn':dnp['mpn'],'package':dnp['package'],**coordinates['rows']['U11']})
    modified[key]=(json.dumps(p)+'\n').encode();bad=output/'wrong-dnp-placement.zip';repack(modified,bad)
    try:verify(bad)
    except ValueError as e:
        if 'DNP placement' not in str(e):raise
        rows.append({'case':'kit_dnp_placed','expected':'DNP placement','detected':str(e),'hashes_recomputed':True,'status':'PASS'})
    else:raise ValueError('Hash-consistent DNP placement was accepted')
    return rows


def build(cli,kicad_python,output):
    output.mkdir(parents=True,exist_ok=True)
    protected=['kicad/GD5434.kicad_pcb','kicad/GD5434.kicad_sch','gerber/543xVL-007-U7-DW.zip','gerber/543xVL-007-U7-NS.zip','gerber/543xVL-007.csv']
    before={n:sha256((ROOT/n).read_bytes()).hexdigest() for n in protected}
    subprocess.run([str(kicad_python),str(ROOT/'kicad/mutation_fixture.py'),'--output',str(output/'pcb')],check=True,capture_output=True)
    fixtures=json.loads((output/'pcb/fixtures.json').read_text());checks=[checked_drc(cli,f) for f in fixtures]
    ipc,records,layers,holes,ties,_,archives=load_inputs(cli)
    baseline=compare(Connectivity(layers,holes),records,ties)
    if any(baseline[k] for k in ['opens','shorts','missing_endpoints','ambiguous_endpoints']):raise ValueError('Baseline CAM connectivity must pass')
    raw=archives['DW'];by_name={f['case']:f for f in fixtures}
    detail=by_name['open_md0']['detail'];a,b=detail['start_mm'],detail['end_mm'];x=(a[0]+b[0])/2;y=-(a[1]+b[1])/2
    layer=1 if detail['layer']=='F.Cu' else 2;name='GD5434-F_Cu.gtl' if layer==1 else 'GD5434-B_Cu.gbl'
    cut=append_plot(raw[name],'%ADD999C,0.4*%\n%LPC*%\nD999*\n'+xy(x,y)+'D03*\n%LPD*%')
    path=output/'open-md0.gbr';path.write_bytes(cut)
    changed={**layers,layer:copper_geometry(GerberFile.open(path))};r=compare(Connectivity(changed,holes),records,ties)
    if '/MD0' not in r['opens']:raise ValueError('Actual Gerber track cut was not detected')
    checks.append({'case':'cam_real_gerber_cut','expected':'/MD0 open','detected_nets':sorted(r['opens']),'fixture_sha256':sha256(cut).hexdigest(),'status':'PASS'})
    bridge=append_plot(raw['GD5434-F_Cu.gtl'],'%ADD999C,0.25*%\n%LPD*%\nD999*\n'+xy(230.505,-114.0425)+'D02*\n'+xy(231.775,-114.0425)+'D01*')
    path=output/'short-u7.gbr';path.write_bytes(bridge)
    r=compare(Connectivity({**layers,1:copper_geometry(GerberFile.open(path))},holes),records,ties)
    if not any({'/D0_ISA','/D1_ISA'}<=set(n) for n in r['shorts'].values()):raise ValueError('Actual Gerber bridge was not detected')
    checks.append({'case':'cam_real_gerber_bridge','expected':'D0_ISA/D1_ISA short','detected_net_groups':list(r['shorts'].values()),'fixture_sha256':sha256(bridge).hexdigest(),'status':'PASS'})
    x,y=by_name['missing_md0_via']['detail']['at_board_mm'];y=-y
    drill=ExcellonFile.from_string(raw['GD5434-PTH.drl'].decode());count=len(drill.objects)
    drill.objects=[o for o in drill.objects if abs(MM(o.x,o.unit)-x)>.000001 or abs(MM(o.y,o.unit)-y)>.000001]
    if len(drill.objects)!=count-1:raise ValueError('Expected exactly one real PTH removal')
    path=output/'missing-via.drl';path.write_bytes(drill.write_to_bytes());parsed=ExcellonFile.open(path)
    changed_holes=[(MM(o.x,o.unit),MM(o.y,o.unit),MM(o.tool.diameter,o.tool.unit)) for o in parsed.objects]
    r=compare(Connectivity(layers,changed_holes),records,ties)
    if '/MD0' not in r['opens']:raise ValueError('Missing real plated hole was not detected')
    checks.append({'case':'cam_real_excellon_missing_via','expected':'/MD0 open','detected_nets':sorted(r['opens']),'fixture_sha256':sha256(path.read_bytes()).hexdigest(),'status':'PASS'})
    checks.extend(kit_mutations(output))
    if before!={n:sha256((ROOT/n).read_bytes()).hexdigest() for n in protected}:raise ValueError('Canonical fabrication inputs changed')
    sources=protected+['engineering/mutations.py','engineering/cam_connectivity.py','kicad/mutation_fixture.py','release/verify_bundle.py','assembly/placement-data.json']
    report={'format':'543xvl-mutation-checks-1','status':'PASS_CHECKER_FAULT_DETECTION','revision':'007','physical_hardware_tested':False,
            'checks':checks,'baseline_cam':'PASS','canonical_inputs_unchanged':True,
            'limitations':['Faults are artificial temporary copies of real project files; this is checker regression coverage, not manufacturing yield or hardware qualification.',
                'A cut may disconnect additional nearby conductors; the expected named net must still be detected.',
                'Kit faults deliberately recompute hashes to exercise population/coordinate consistency beyond corruption detection.'],
            'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in sources}}
    (ROOT/'engineering/mutations.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
    print('PASS:',len(checks)-1,'real-file fault cases; baseline passed; canonical inputs unchanged')
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cli',type=Path,required=True);p.add_argument('--kicad-python',type=Path,required=True)
    p.add_argument('--output',type=Path,default=ROOT/'release/generated/mutations');a=p.parse_args();build(a.cli,a.kicad_python,a.output.resolve())
