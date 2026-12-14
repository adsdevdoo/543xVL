"""Run bounded illustrative LS38/VDD circuits in the real ngspice shared engine."""
import ctypes
import ctypes.util
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import tempfile
ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'engineering/simulation'

class Spice:
    def __init__(self):
        path=os.environ.get('NGSPICE_LIBRARY') or ('C:/Program Files/KiCad/9.0/bin/ngspice.dll' if os.name=='nt' else ctypes.util.find_library('ngspice'))
        if not path:raise RuntimeError('Install libngspice0 or set NGSPICE_LIBRARY')
        self.directory=os.add_dll_directory(str(Path(path).parent)) if os.name=='nt' else None
        self.dll=ctypes.CDLL(path);self.messages=[]
        self.callback=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_void_p)(self.output)
        self.dll.ngSpice_Init.argtypes=[ctypes.c_void_p]*7
        if self.dll.ngSpice_Init(self.callback,None,None,None,None,None,None):raise RuntimeError('ngspice initialization failed')
        self.dll.ngSpice_Circ.argtypes=[ctypes.POINTER(ctypes.c_char_p)]
        self.dll.ngSpice_Command.argtypes=[ctypes.c_char_p]
        self.command('version')
        self.version=next((s.strip('* ') for s in self.messages if 'ngspice-' in s),'unknown')
    def output(self,s,i,u):self.messages.append(s.decode(errors='replace'));return 0
    def command(self,text):
        if self.dll.ngSpice_Command(text.encode()):raise RuntimeError('ngspice command failed: '+text)
    def run(self,netlist):
        self.messages=[]
        lines=[s.encode('ascii') for s in netlist.splitlines()]+[None]
        if self.dll.ngSpice_Circ((ctypes.c_char_p*len(lines))(*lines)):raise RuntimeError('Circuit rejected')
        self.command('run');self.command('set wr_singlescale');self.command('set wr_vecnames')
        with tempfile.TemporaryDirectory(prefix='spice-543-') as tmp:
            path=Path(tmp)/'wave.dat'
            previous=os.getcwd()
            try:
                os.chdir(tmp);self.command('wrdata wave.dat v(out)')
            finally:os.chdir(previous)
            rows=[[float(v) for v in s.split()] for s in path.read_text().splitlines()[1:] if s.strip()]
        self.command('destroy all');self.command('remcirc')
        if any('error' in s.lower() or 'aborted' in s.lower() for s in self.messages):raise RuntimeError('\n'.join(self.messages))
        if len(rows)<20 or any(not math.isfinite(v) for row in rows for v in row):raise RuntimeError('Invalid waveform')
        return rows

def pullup(v,r,c,leak):
    return f'''LS38 open collector release: illustrative R33 model
Vcc supply 0 {v}
Rpull supply out {r}
Cload out 0 {c}
Ileak out 0 {leak}
Vlow low 0 .4
Ssink out low control 0 sink
Vcontrol control 0 PULSE(5 0 1u 1p 1p 20u 40u)
.model sink SW(Ron=.001 Roff=1e12 Vt=2 Vh=.1)
.options reltol=1e-6 abstol=1e-12
.tran 2n 10u
.end
'''

def supply(v,r,l,c,esr):
    return f'''VDD lumped load step: assumed connector/PCB impedance
Vcc supply 0 {v}
Rsource supply before_l {r}
Lsource before_l out {l}
Resr out cap {esr}
Cdec cap 0 {c}
Iload out 0 PULSE(.1 .5 10u 100n 100n 200u 400u)
.options reltol=1e-6 abstol=1e-12
.tran 10n 100u
.end
'''

def crossing(rows,level,start):
    for (t0,v0),(t1,v1) in zip(rows,rows[1:]):
        if t1>=start and v0<level<=v1:return t0+(level-v0)/(v1-v0)*(t1-t0)-start
    return None

def build():
    HERE.mkdir(exist_ok=True);spice=Spice();cases=[]
    tolerance=json.loads((ROOT/'engineering/electrical.json').read_text())['resistor_tolerance_with_tcr']
    for v in [4.75,5.25]:
        for cap in [15,45,150]:
            r=4700*(1+tolerance);leak=.000290;c=cap*1e-12
            name=f'ls38-{v}-{cap}pf';net=pullup(v,r,c,leak);rows=spice.run(net)
            final=v-r*leak;expected=-r*c*math.log((final-2)/(final-.4))
            measured=crossing(rows,2,1e-6)
            if abs(rows[-1][1]-final)>.0001 or measured is None or abs(measured-expected)>3e-9:raise ValueError('LS38 analytical cross-check failed')
            cases.append({'id':name,'kind':'LS38','parameters':{'vcc_v':v,'pullup_ohm':r,'load_pf':cap,'off_plus_receiver_leak_a':leak},'metrics':{'final_v':rows[-1][1],'release_to_2v_ns':measured*1e9,'analytic_to_2v_ns':expected*1e9},'wave':rows[::max(1,len(rows)//300)]+[rows[-1]]})
            (HERE/(name+'.cir')).write_text(net,encoding='ascii')
    for v in [4.75,5.0]:
        for extra in [.02,.1]:
            for cap in [1,10]:
                r=.0025+extra;l=20e-9;c=cap*1e-6;esr=.05
                name=f'vdd-{v}-{extra}-{cap}uf';net=supply(v,r,l,c,esr);rows=spice.run(net)
                if abs(rows[-1][1]-(v-.5*r))>.0001:raise ValueError('VDD DC cross-check failed')
                cases.append({'id':name,'kind':'VDD','parameters':{'source_v':v,'r50_r51_parallel_max_ohm':.0025,'assumed_extra_series_ohm':extra,'assumed_inductance_nh':20,'assumed_effective_cap_uf':cap,'assumed_esr_ohm':esr,'load_a':[.1,.5],'load_rise_ns':100},'metrics':{'min_v':min(x[1] for x in rows),'final_v':rows[-1][1],'dc_expected_v':v-.5*r},'wave':rows[::max(1,len(rows)//300)]+[rows[-1]]})
                (HERE/(name+'.cir')).write_text(net,encoding='ascii')
    result={'format':'543xvl-simulations-1','revision':'007','status':'ILLUSTRATIVE_MODELS','physical_hardware_tested':False,'engine':spice.version,
        'cases':cases,'limitations':['LS38 uses an ideal 0.4 V clamp, switch and constant worst-case HIGH leakage; no manufacturer transistor model, propagation delay, temperature dynamics or LOW input-current model. The rising-edge RC cross-check does not qualify a timing path.','15/45/150 pF are assumed total loads, not extracted PCB capacitance.','VDD effective capacitance, ESR, inductance, load slew and extra contact/PCB resistance are scenarios, not measurements or guaranteed component limits. No regulator/PSU loop or spatial decoupling model.','At a 4.75 V source any series drop reduces the voltage below 4.75 V; this conditional model does not invalidate the original Samsung choice. Measure the built card.'],
        'sources':['engineering/electrical.json: R33 and R50/R51 DC bounds','datasheets/ti/SN74LS38.pdf','https://ngspice.sourceforge.io/shared.html'],
        'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in ['engineering/simulate.py','engineering/electrical.json']},
        'netlist_sha256':{p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob('*.cir'))}}
    (ROOT/'engineering/simulations.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(spice.version,len(cases),'simulations; analytical cross-checks PASS')
    return result
if __name__=='__main__':build()
