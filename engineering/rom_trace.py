"""Validate real 86Box ROM I/O and connect selected control writes to LINK source lines."""
from collections import Counter,defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'diagnostics'))
from report import parse
SELECTED={'SR06','SR0F','SR16','SR1E','SR1F','CR11','CR27','GR18','MISC','VGA_ENABLE','46E8','0102','0100'}


def check_instruction(rom,ip,after,direction,width,port):
    if not 0<=ip<after<=len(rom):raise ValueError('I/O address outside original ROM')
    code=rom[ip:after];operand32=False;i=0
    while i<len(code) and code[i] in [0x26,0x2e,0x36,0x3e,0x64,0x65,0x66,0x67]:
        if code[i]==0x66:operand32=True
        i+=1
    if i>=len(code):raise ValueError('No I/O opcode')
    op=code[i];ins=op in [0xe4,0xe5,0xec,0xed];outs=op in [0xe6,0xe7,0xee,0xef]
    if not(ins or outs) or direction!=('R' if ins else 'W'):raise ValueError('Trace opcode/direction mismatch')
    expected_width=1 if op%2==0 else 4 if operand32 else 2
    immediate=op in [0xe4,0xe5,0xe6,0xe7]
    if width!=expected_width or len(code)!=i+1+int(immediate) or immediate and code[-1]!=port:raise ValueError('Trace instruction width/port mismatch')


def decode(raw,rom,source_lines):
    text=raw.decode('ascii').splitlines()
    if text[0]!='MK543X_IO,1' or text[-1]!='END,DOS_MARKER':raise ValueError('Truncated trace')
    index={};rows=[];counts=Counter();writes=0;mapped=0;last={}
    for ordinal,line in enumerate(text[1:-1],1):
        v=line.split(',')
        if len(v)!=8 or v[0]!='IO' or v[1] not in ['R','W'] or v[2] not in ['1','2','4'] or v[3]!='C000':raise ValueError('Malformed I/O record')
        direction=v[1];width=int(v[2]);ip,after,port,value=[int(x,16) for x in v[4:]]
        if value>=1<<(8*width):raise ValueError('I/O value exceeds width')
        check_instruction(rom,ip,after,direction,width,port)
        counts[f'{direction}:{port:04X}']+=1
        if direction!='W':continue
        writes+=1
        if ip in source_lines:mapped+=1
        for offset in range(width):
            p=port+offset;b=(value>>(8*offset))&255;key=None
            if p in [0x3c4,0x3ce,0x3b4,0x3d4]:index[p]=b
            elif p in [0x3c5,0x3cf,0x3b5,0x3d5] and p-1 in index:
                key={0x3c5:'SR',0x3cf:'GR',0x3b5:'CR',0x3d5:'CR'}[p]+f'{index[p-1]:02X}'
            elif p in [0x3c2,0x3c3,0x46e8,0x102,0x100]:
                key={0x3c2:'MISC',0x3c3:'VGA_ENABLE'}.get(p,f'{p:04X}')
            if key in SELECTED:
                if ip not in source_lines:raise ValueError('Selected write lacks exact LINK source line')
                rows.append({'event':ordinal,'ip':ip,'port':p,'register':key,'value':b})
                last[key]=b
    if writes<1000 or mapped!=writes:raise ValueError('Incomplete/unmapped real-ROM write trace')
    return {'event_count':len(text)-2,'write_count':writes,'mapped_write_count':mapped,
            'io_counts':dict(sorted(counts.items())),'control_writes':rows,'last_control_write':last}


def build():
    evidence=ROOT/'emulator/trace-evidence';manifest=json.loads((evidence/'results.json').read_text())
    if manifest['status']!='PASS':raise ValueError('Trace evidence failed')
    for n,h in manifest['source_sha256'].items():
        if sha256((ROOT/n).read_bytes()).hexdigest()!=h:raise ValueError('Stale trace evidence: '+n)
    mapping=json.loads((ROOT/'rom/rebuilt/vlb-source-map.json').read_text(encoding='utf8'))
    if sha256((ROOT/'rom/source_map.py').read_bytes()).hexdigest()!=mapping['generator_sha256']:raise ValueError('Stale source-map generator')
    for n,h in mapping['source_sha256'].items():
        if sha256((ROOT/n).read_bytes()).hexdigest()!=h:raise ValueError('Original source differs: '+n)
    rom=(ROOT/'rom/rebuilt/alpine-1.10b-vlb.bin').read_bytes()
    if sha256(rom).hexdigest()!=mapping['rom_sha256']:raise ValueError('Map ROM mismatch')
    lines=defaultdict(list)
    for r in mapping['lines']:lines[r['offset']].append({k:v for k,v in r.items() if k!='offset'})
    runs={};used=set()
    for run in manifest['runs']:
        card=run['card'];d=evidence/('gd'+card)
        packed=(d/'rom-io.csv.gz').read_bytes();raw=gzip.decompress(packed);regs=(d/'regs.txt').read_bytes()
        for actual,expected in [(sha256(packed).hexdigest(),run['gzip_sha256']),(sha256(raw).hexdigest(),run['trace_sha256']),
                                (sha256(regs).hexdigest(),run['regs_sha256']),(sha256((d/'86box.cfg').read_bytes()).hexdigest(),run['config_sha256'])]:
            if actual!=expected:raise ValueError('Trace payload hash mismatch')
        r=decode(raw,rom,lines);snapshot=parse(regs.decode('cp437'))['registers']
        if snapshot!=run['registers']:raise ValueError('Register evidence changed')
        r['snapshot']=snapshot
        r['snapshot_comparison']={key:{'last_write':r['last_control_write'].get(key),'readback':value,
             'equal':r['last_control_write'].get(key)==value if key in r['last_control_write'] else None} for key,value in snapshot.items()}
        r['raw_gzip']='emulator/trace-evidence/gd'+card+'/rom-io.csv.gz'
        r['raw_sha256']=run['trace_sha256'];runs[card]=r;used.update(x['ip'] for x in r['control_writes'])
    if set(runs)!={'5430','5434'}:raise ValueError('Both Cirrus traces are required')
    result={'format':'543xvl-rom-trace-1','status':'PASS_TRACE_INTEGRITY','revision':'007','physical_hardware_tested':False,
            'scope':manifest['scope'],'runs':runs,'source_lines':{str(ip):lines[ip] for ip in sorted(used)},
            'snapshot_differences':{k:{c:runs[c]['snapshot'].get(k) for c in runs} for k in sorted(set(runs['5430']['snapshot'])|set(runs['5434']['snapshot'])) if runs['5430']['snapshot'].get(k)!=runs['5434']['snapshot'].get(k)},
            'limitations':['Event order is captured, not nanoseconds or physical bus timing.',
                'The observer records only accesses executed from CS=C000 to VGA/enable ports; other software accesses are outside the trace.',
                'The displayed table contains selected control writes; complete compressed I/O logs include all recorded reads/writes.',
                'Last written bytes need not equal effective register readback: masks, read-only fields and later callers matter.',
                'Exact LINK /l entries may point to macro call sites. Multiple source entries at one offset are retained.',
                'The instrumented interpreter is separate from the pinned Windows regression emulator. ROM bytes are identical.'],
            'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in ['engineering/rom_trace.py','emulator/trace-evidence/results.json','rom/rebuilt/vlb-source-map.json']}}
    (ROOT/'engineering/rom-trace.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    print('PASS: original opcodes, every write source line, both traces and register captures verified')
    return result


if __name__=='__main__':build()
