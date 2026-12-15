"""Conservative transition envelopes; missing DIR delays remain unknown, not typical values."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMITS = ROOT/'engineering/bus-timing-limits.json'


def bounds(item):
    """Zero is only a causal lower envelope when the manufacturer gives no minimum."""
    lo, hi = item['min'], item['max']
    for value in (lo, hi):
        if value is not None and (isinstance(value, bool) or not math.isfinite(value) or value < 0):
            raise ValueError('Delays must be finite nonnegative numbers or null')
    if lo is not None and hi is not None and lo > hi:
        raise ValueError('Reversed delay bounds')
    return (0 if lo is None else lo, math.inf if hi is None else hi)


def gate(start, stop, on, off):
    a, b = bounds(on); c, d = bounds(off)
    return (start+a, start+b, stop+c, stop+d)


def intersect(a, b):
    return (max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]))


def envelope(x):
    def span(lo, hi):
        return [lo, None if math.isinf(hi) else hi] if lo < hi else None
    return {'possible_active_ns': span(x[0], x[3]), 'definite_active_ns': span(x[1], x[2]),
            'start_ns': [x[0], None if math.isinf(x[1]) else x[1]],
            'stop_ns': [x[2], None if math.isinf(x[3]) else x[3]]}


def overlap(a, b):
    possible = (max(a[0], b[0]), min(a[3], b[3]))
    definite = (max(a[1], b[1]), min(a[2], b[2]))
    def span(v):
        return [v[0], None if math.isinf(v[1]) else v[1]] if v[0] < v[1] else None
    return {'possible_ns': span(possible), 'definite_ns': span(definite)}


def evaluate(limits, rom_name, events, dir_assumption=None):
    required = {'erom_fall', 'erom_rise', 'memr_fall', 'memr_rise', 'address_valid', 'host_on', 'end'}
    if set(events) != required or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in events.values()):
        raise ValueError('Exactly seven finite event times are required')
    e = events
    if not (-1000 <= e['address_valid'] <= min(e['erom_fall'], e['memr_fall']) and
            0 <= e['erom_fall'] < e['erom_rise'] < e['end'] <= 10000 and
            0 <= e['memr_fall'] < e['memr_rise'] < e['end'] and 0 <= e['host_on'] < e['end']):
        raise ValueError('Invalid single-read event ordering/range')
    u, r = limits['u7'], limits['roms'][rom_name]
    direction = dir_assumption or {'on': u['dir_on'], 'off': u['dir_off']}
    if set(direction) != {'on', 'off'}:
        raise ValueError('DIR assumptions require on and off bounds')
    on, off = bounds(direction['on']), bounds(direction['off'])
    enabled = gate(e['erom_fall'], e['erom_rise'], u['oe_on'], u['oe_off'])
    before = (-math.inf, -math.inf, e['memr_fall']+off[0], e['memr_fall']+off[1])
    after = (e['memr_rise']+on[0], e['memr_rise']+on[1], math.inf, math.inf)
    read = gate(e['memr_fall'], e['memr_rise'], direction['on'], direction['off'])
    rom = intersect(gate(e['erom_fall'], e['erom_rise'],
                         {'min':r['ce_active_min'], 'max':r['ce_valid']}, r['ce_off']),
                    gate(e['memr_fall'], e['memr_rise'],
                         {'min':r['oe_active_min'], 'max':r['oe_valid']}, r['oe_off']))
    drivers = {'ROM_XD':rom, 'U7_XD_before':intersect(enabled,before),
               'U7_XD_after':intersect(enabled,after), 'U7_ISA':intersect(enabled,read),
               'HOST_ISA':(e['host_on'],e['host_on'],e['end'],e['end'])}
    conflicts = []
    for net, names in [('XD',['ROM_XD','U7_XD_before','U7_XD_after']), ('ISA',['U7_ISA','HOST_ISA'])]:
        for a,b in combinations(names,2):
            v = overlap(drivers[a],drivers[b])
            if v['possible_ns']:
                conflicts.append({'bus':net,'drivers':[a,b],**v})
    ready = max(e['address_valid']+r['address_valid'], e['erom_fall']+r['ce_valid'],
                e['memr_fall']+r['oe_valid'])
    isa_ready = max(ready+u['data']['max'], enabled[1], read[1])
    missing = not math.isfinite(on[1]) or not math.isfinite(off[1])
    return {'rom':rom_name,'part':r['part'],'events_ns':events,'dir_assumption':dir_assumption,
            'conclusion':'UNKNOWN_DIR_TIMING' if missing else 'POSSIBLE_OVERLAP_IN_ASSUMED_MODEL' if conflicts else 'NO_OVERLAP_IN_ASSUMED_MODEL',
            'drivers':{n:envelope(x) for n,x in drivers.items()}, 'overlaps':conflicts,
            'rom_data_valid_by_ns':ready,'isa_data_valid_by_ns':None if math.isinf(isa_ready) else isa_ready,
            'physical_qualification':'REVIEW_REQUIRED'}


def build():
    limits = json.loads(LIMITS.read_text())
    base = dict(erom_fall=0,erom_rise=400,memr_fall=40,memr_rise=400,address_valid=-100,host_on=450,end=600)
    assumptions = {'on':{'min':0,'max':40},'off':{'min':0,'max':28}}
    cases = [
        ('simultaneous_release','Одновременное снятие /EROM и /MEMR',base,None),
        ('late_erom','/EROM снимается на 40 нс позже /MEMR',{**base,'erom_rise':440},None),
        ('early_host','Хост начинает передачу через 10 нс',{**base,'host_on':410},None),
        ('assumed_dir','Предположение DIR: включение 0–40, отключение 0–28 нс',base,assumptions),
        ('assumed_guard','Предположение DIR и пауза вокруг переключения направления',
         {**base,'memr_fall':0,'erom_fall':60,'erom_rise':400,'memr_rise':460,'host_on':500},assumptions),
    ]
    from bus_logic import build as validate_pin_contracts
    validate_pin_contracts()
    result={'format':'543xvl-bus-timing-1','revision':'007','physical_hardware_tested':False,
            'limits':limits,'cases':[dict(id=name,title=title,**evaluate(limits,rom,e,d))
                                    for rom in limits['roms'] for name,title,e,d in cases],
            'limitations':[
                'Transition envelopes are conservative independent OE/DIR gates, not a transistor-level LS245 model.',
                'Missing minimum is represented by the causal lower envelope zero, never a specified zero delay.',
                'Missing maximum remains unbounded/null. DIR assumptions are user scenarios, not manufacturer specifications.',
                'Concurrent drive means possible contention if values differ; no current or damage prediction is made.',
                'ROM active output is distinct from valid data. Valid-data limits only bound the latest activation.',
                'Only one settled read pulse is modeled; glitches, inertial filtering, reset and internal GPU decode are excluded.',
                'Input edges are supplied scenarios, not captured ISA/VLB cycles. Traces, loading and temperature qualification remain open.',
                'No-overlap under assumed delays is not physical PASS. Only one ROM is fitted; Flash writes remain external.'
            ],
            'source_sha256':{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in [
                'engineering/bus_timing.py','engineering/bus-timing-limits.json','engineering/bus_logic.py',
                'engineering/schematic-data.json',limits['u7']['source'],*[r['source'] for r in limits['roms'].values()]]}}
    (ROOT/'engineering/bus-timing.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    print('Built ten transition-envelope scenarios; physical qualification remains REVIEW_REQUIRED')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scenario',type=Path,help='JSON with rom, events_ns and optional dir_assumption')
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    if a.scenario:
        s=json.loads(a.scenario.read_text());r=evaluate(json.loads(LIMITS.read_text()),s['rom'],s['events_ns'],s.get('dir_assumption'))
        text=json.dumps(r,indent=2)+'\n'
        if a.output:a.output.write_text(text,encoding='utf8')
        else:print(text)
    else:build()
