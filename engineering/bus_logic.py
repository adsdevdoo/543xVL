"""Exhaustive, zero-delay digital contracts for the fitted external glue logic.
EROM is an input to this model: the Cirrus internal address decoder is not emulated.
"""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def rom_bus(erom,memr,host,roms=1,invert_dir=False,invert_oe=False):
    direction=memr ^ invert_dir
    rom_on=not erom and not (memr ^ invert_oe)
    a=['host'] if host else []
    b=['ROM'+str(i+1) for i in range(roms)] if rom_on else []
    if not erom:(b if direction else a).append('U7')
    return {'erom_n':erom,'memr_n':memr,'host_drives_ISA':bool(host),'rom_devices':roms,
      'direction':'Hi-Z' if erom else 'ISA → XD' if direction else 'XD → ISA',
      'ISA_drivers':a,'XD_drivers':b,'contention':len(a)>1 or len(b)>1,
      'read_path':not erom and not memr and not direction and rom_on and roms==1 and not host}

def oc_nand(a,b,pullup=True):
    if a==1 and b==1:return 0
    if a==0 or b==0:return 1 if pullup else 'Z'
    return 'X'

def ls38(eecs,esync,evideo,pullups=(True,True,True)):
    enable=oc_nand(eecs,eecs,pullups[0])
    return {'EECS':eecs,'ESYNC':esync,'EVIDEO':evideo,'U10.3':enable,
      'MID1':oc_nand(enable,esync,pullups[1]),'MID3':oc_nand(enable,evideo,pullups[2])}

def build():
    nets=json.loads((ROOT/'engineering/schematic-data.json').read_text())['nets']
    lookup={(p['ref'],p['pin']):n for n,ps in nets.items() for p in ps}
    expected={('U7','1'):'/MEMR',('U7','19'):'/EROM',('U8','20'):'/EROM',('U8','22'):'/MEMR',
      ('U8A1','23'):'/EROM',('U8A1','25'):'/MEMR',('U14','5'):'/NOR',('U14','1'):'/SA24',
      ('U14','2'):'/SA23',('U14','3'):'/SA22',('U14','12'):'/NOR_1',('U14','13'):'/NOR_2',
      ('U10','1'):'Net-(U1-EECS)',('U10','2'):'Net-(U1-EECS)',('U10','3'):'Net-(R33-Pad2)',
      ('U10','4'):'Net-(R33-Pad2)',('U10','9'):'Net-(R33-Pad2)',('U10','5'):'ESYNC',
      ('U10','10'):'EVIDEO',('U10','6'):'MID1',('U10','8'):'MID3'}
    for i in range(8):expected['U7',str(i+2)]='/D'+str(i)+'_ISA';expected['U7',str(18-i)]='/XD'+str(i)
    for pin in ['4','8','9','10','11']:expected['U14',pin]='GND'
    for ref,net in [('R33','Net-(R33-Pad2)'),('R35','MID1'),('R31','MID3')]:
        expected[ref,'1']='VCC';expected[ref,'2']=net
    for p,n in expected.items():
        if lookup[p]!=n:raise ValueError('Changed logic wiring: '+str(p))
    rows=[rom_bus(*v) for v in product([0,1],repeat=3)]
    # Legal stable cycles; deselected ROM, read and host write.
    legal=[rom_bus(1,1,0),rom_bus(1,0,0),rom_bus(0,0,0),rom_bus(0,1,1),rom_bus(1,1,1)]
    assert all(not r['contention'] for r in legal) and legal[2]['read_path']
    faults={'reversed_DIR_on_read':rom_bus(0,0,0,invert_dir=True),
      'inverted_ROM_OE_on_write':rom_bus(0,1,1,invert_oe=True),
      'two_ROMs_fitted':rom_bus(0,0,0,roms=2),'host_drives_during_ROM_read':rom_bus(0,0,1)}
    assert all(r['contention'] for r in faults.values())
    report={'format':'543xvl-bus-logic-1','revision':'007','status':'PASS_STATIC_CONTRACTS',
      'physical_hardware_tested':False,'pin_contracts':{r+'.'+p:n for (r,p),n in expected.items()},
      'rom_states':rows,'legal_cycles':legal,'negative_cases':faults,
      'ls38_states':[ls38(*v) for v in product([0,1],repeat=3)],
      'missing_R33':ls38(0,1,1,(False,True,True)),
      'nor_states':[dict(zip(['SA24','SA23','SA22','NOR_1','NOR_2'],v),LOMEM=int(not any(v))) for v in product([0,1],repeat=5)],
      'limitations':['EROM supplied externally; internal GPU decode, ISA/VLB protocol and reset sequencing are not implemented.',
        'Zero-delay truth tables do not prove absence of transient contention. MEMR feeds both U7.DIR and ROM.OE: propagation delays differ.',
        'Two ROMs must never be populated together. One DIP or one PLCC is supported.',
        'LS38 is open collector: missing pull-up is Z/X, never an assumed HIGH. Analogue rise time remains in simulations.json.',
        'JP3 NOR inputs are explicit logic inputs; open or floating straps are not assumed to be zero.',
        'Flash writes are off-board only. ISA → XD is a transceiver direction, not support for in-system programming.'],
      'sources':['datasheets/ti/SN74LS245.pdf pp.3,8','datasheets/ti/SN74LS38.pdf logic diagram','datasheets/ti/SN74F260.pdf p.1'],
      'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in ['engineering/bus_logic.py','engineering/schematic-data.json','datasheets/ti/SN74LS245.pdf','datasheets/ti/SN74LS38.pdf','datasheets/ti/SN74F260.pdf']}}
    assert report['missing_R33']['U10.3']=='Z' and report['missing_R33']['MID1']=='X'
    (ROOT/'engineering/bus-logic.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
    print('PASS: pin contracts, 8 ROM states, 8 LS38 states, 32 NOR states and five fault scenarios')
    return report
if __name__=='__main__':build()
