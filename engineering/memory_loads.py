"""Trace each memory signal through fitted termination/strap resistors.

Pin budgets are Cirrus v6.0 pp.14-16; memory limits come from the selected PDF.
This is a pin-load check, not a transmission-line/timing simulation.
"""
import re
def memory_loads(nets, rows, strap_tolerance, series_tolerance, dram):
    parts={r['ref']:r for r in rows if r['qty'] and r['ref']}
    lookup={(p['ref'],p['pin']):n for n,ps in nets.items() for p in ps}
    graph={n:set() for n in nets}
    for ref in [*(f'R{i}' for i in range(6,14)),'RAS0','RAS1','RN1','RN2','RN3']:
        if ref not in parts:continue
        assert parts[ref]['value']=='22',('Changed memory termination',ref)
        pairs=[('1','8'),('2','7'),('3','6'),('4','5')] if ref.startswith('RN') else [('1','2')]
        for a,b in pairs:
            if (ref,a) not in lookup or (ref,b) not in lookup:continue
            a,b=lookup[ref,a],lookup[ref,b];graph[a].add(b);graph[b].add(a)
    report=[]
    for net,pins in nets.items():
        for pin in pins:
            signal=pin['function']
            if pin['ref']!='U1' or not re.fullmatch(r'(MD\d+|MA\d+|RAS[01]|CAS\d+|WE)',signal):continue
            seen=set();todo=[net]
            while todo:
                n=todo.pop()
                if n in seen:continue
                seen.add(n);todo.extend(graph[n]-seen)
            receivers=[p for n in sorted(seen) for p in nets[n] if p['ref'] in ['U2','U3','U4','U5']]
            drive=8 if signal.startswith('MD') else 12
            budget=150 if signal.startswith('MA') or signal=='WE' else 50
            cap=sum(dram['address_input_cap_max_pf'] if re.fullmatch(r'A\d+',p['function'])
                    else dram['data_input_cap_max_pf'] if p['function'].startswith('DQ')
                    else dram['control_input_cap_max_pf'] for p in receivers)
            report.append({'signal':signal,'gpu_pin':pin['pin'],'nets':sorted(seen),'dram_pins':receivers,
                'high_low_drive_ma':drive,'specified_load_pf':budget,'dram_pin_cap_pf':cap,
                'remaining_for_tracks_probe_other_pins_pf':budget-cap,'dram_dc_leak_max_ua':dram['input_leak_max_a']*1e6*len(receivers),
                'series_high_drop_max_v':(22*(1+series_tolerance)*dram['input_leak_max_a']*len(receivers) if len(seen)>1 else 0),
                'strap_high_load_ma_upper':sum(5.25/(6800*(1-strap_tolerance))*1000 for ref in ['R1','R2','R3','R4','R5'] if ref in parts and lookup.get((ref,'2'))==net),
                'status':'PIN_LOAD_ONLY' if receivers else 'NO_DRAM_RECEIVER'})
    assert sum(r['signal'].startswith('MD') for r in report)==64
    assert all(r['dram_dc_leak_max_ua']+r['strap_high_load_ma_upper']*1000<=r['high_low_drive_ma']*1000 and r['dram_pin_cap_pf']<=r['specified_load_pf'] for r in report),[r for r in report if r['dram_pin_cap_pf']>r['specified_load_pf']]
    return sorted(report,key=lambda r:r['signal'])
