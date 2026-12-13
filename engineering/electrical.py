"""Reproducible, explicitly bounded DC/load/timing review from archived manufacturer data."""
from hashlib import sha256
import html
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'assembly'))
from generate import generate
sys.path.insert(0,str(ROOT))
from engineering.build_web import page
def calculate():
    limits=json.loads((HERE/'electrical-limits.json').read_text(encoding='utf8'));s=limits['sources'];c=limits['conditions'];vmin=c['supply_min_v'];vmax=c['supply_max_v']
    tol=c['resistor_initial_tolerance']+c['resistor_tcr_per_k']*max(abs(c['temperature_min_c']-c['resistor_reference_c']),abs(c['temperature_max_c']-c['resistor_reference_c']))
    sch=json.loads((HERE/'schematic-data.json').read_text(encoding='utf8'));nets=sch['nets']
    configs={name:generate(opts) for name,opts in [('dip',{}),('plcc',{'rom':'plcc'}),('flash',{'rom':'flash','dual_bios':True})]}
    parts={r['ref']:r for r in configs['flash']['rows'] if r['qty'] and r['ref']}
    expected={'R103':'10k','R104':'1k','R102':'1k','R33':'10k','R31':'12k','R35':'12k'}
    for ref,value in expected.items():
        if parts[ref]['value']!=value:raise ValueError('Re-audit changed component '+ref)
    def members(n):return {(p['ref'],p['pin']) for p in nets[n]}
    assert {('U8','1'),('R103','1'),('JP4','1'),('SW1','2')}<=members('/ROM_BANK')
    assert members('Net-(R33-Pad2)')=={('R33','2'),('U10','3'),('U10','4'),('U10','9')}
    for n in range(8):assert {('U8',str([11,12,13,15,16,17,18,19][n])),('U7',str(18-n))}<=members('/XD'+str(n))
    rows=[]
    def row(id,title,status,values,detail,sources):rows.append(dict(id=id,title=title,status=status,values=values,detail=detail,sources=sources))
    hi=10000*(1+tol);lo=10000*(1-tol);pull_hi=1000*(1+tol);pull_lo=1000*(1-tol);leak=s['flash']['input_leak_max_a']
    lowmax=(vmax/lo+leak)/(1/lo+1/pull_hi);lowmin=(vmin/hi-leak)/(1/hi+1/pull_lo);highmin=vmin-leak*hi
    row('bank-divider','A15 Flash: R103/R104 и JP4/SW1','PASS',{'low_min_v':lowmin,'low_max_v':lowmax,'low_margin_v':.8-lowmax,'high_min_v':highmin,'high_margin_v':highmin-2,'max_divider_ma':1000*vmax/(lo+pull_lo)},'Полная область 0..70 °C с начальным допуском и TCR резисторов; утечка A15 ±1 µA. Паразитные токи/загрязнение платы не включены.',['flash','resistors'])
    row('eprom-selector-current','Ограничение тока при ошибочной EPROM-комплектации','PASS',{'max_r104_current_ma':1000*vmax/pull_lo,'max_r104_power_mw':1000*vmax*vmax/pull_lo,'resistor_rating_mw':125},'Это проверка ограничения тока R104, а не разрешение сочетать EPROM с переключением банков.',['resistors'])
    row('led','D3/R102: консервативные верхние границы','CONDITIONAL',{'max_current_ma':1000*vmax/pull_lo,'max_r102_power_mw':1000*vmax*vmax/pull_lo,'max_led_power_mw':1000*vmax*vmax/(4*pull_lo)},'При VF≥0; для мощности LED максимум функции VF*(VCC−VF)/R. Пределы LED приведены при 25 °C, яркость и работа в горячем корпусе не подтверждены.',['led','resistors'])
    for name in ['flash','eprom']:
        r=s[name];buf=s['ls245'];row(name+'-data',('SST27SF512' if name=='flash' else 'M27C256B')+' → U7, один вход на XD0..7','PASS',{'high_margin_v':r['voh_min_v']-buf['vih_min_v'],'low_margin_v':buf['vil_max_v']-r['vol_max_v'],'high_load_ua':buf['iih_max_a']*1e6,'low_load_ma':buf['iil_max_a']*1e3,'dc_fanout_limit':int(min(r['voh_test_a']/buf['iih_max_a'],r['vol_test_a']/buf['iil_max_a']))},'DIP/PLCC взаимоисключающие; в каждом варианте на ROM-выходе один вход U7. Учтены паспортные уровни/токи, без запаса на шум и ёмкостную нагрузку.',[name,'ls245'])
    row('f260-gpu','U14.5 → U1.48 (/NOR)','PASS',{'high_margin_v':s['f260']['voh_min_v']-s['gpu']['vih_min_v'],'low_margin_v':s['gpu']['vil_max_v']-s['f260']['vol_max_v'],'input_high_ua':10,'input_low_ua_conservative':45,'gate_delay_max_ns':6.5},'Один вход GPU. Для LOW взят худший из опубликованных обычных и подтянутых входов. Задержка U14 гарантирована при указанной в PDF нагрузке; это не полный путь декодирования.',['f260','gpu'])
    row('erom','U1 EROM → U7 CE и выбранный ROM CE','PASS',{'max_high_load_ua':30,'max_low_load_ma':.21,'high_margin_v':.4,'low_margin_v':.3},'Худшая нагрузка из выбранных ROM: 10 µA + вход U7 20/200 µA. Использованы пределы стандартного выходного буфера Cirrus; динамическая нагрузка и временные интервалы проверяются отдельно.',['gpu','ls245','eprom','flash'])
    oc=s['ls38']
    for ref,resistance,loads in [('R33',10000,2),('R31',12000,0),('R35',12000,0)]:
        current=oc['off_leak_max_a']+loads*oc['iih_max_a'];vhigh=vmin-resistance*(1+tol)*current
        row(ref+'-pullup',ref+' / выход open-collector U10','REVIEW_REQUIRED',{'high_lower_bound_v':vhigh,'high_margin_vs_2v_v':vhigh-2,'low_current_ma_upper':1000*(vmax/(resistance*(1-tol))+loads*oc['iil_max_a'])},'Расчёт с максимальной утечкой выключенного LS38 250 µA (условие теста VOH=5.5 V). '+('Два входа LS38 добавляют 40 µA; гарантированный HIGH≥2 V из этих пределов не получается. Кандидат 4.7k даёт '+f'{vmin-4700*(1+tol)*current:.3f}'+' V при тех же допущениях.' if loads else 'Внешний монитор/кабель не учтён: это MID/DDC-ветвь, её итоговый уровень зависит и от внешних подтяжек. Даже без них консервативный запас не подтверждён.')+' Это ограничение доказательства по даташиту, а не измеренный отказ. Номиналы платы 005 здесь не изменены.',['ls38','resistors'])
    row('dram-level','U1 → DRAM: запас HIGH по общим DC-пределам','REVIEW_REQUIRED',{'gpu_voh_min_v':2.4,'dram_vih_min_v':2.4,'static_high_margin_v':0,'static_low_margin_v':.3},'Общий предел стандартного буфера GPU совпадает с VIH DRAM; положительный запас на шум не следует из этих двух чисел. Нужны pin-specific drive class, реальные уровни/нагрузка и контроль формы. Обратный путь DRAM→GPU имеет 0.4 V HIGH и 0.4 V LOW.',['gpu','dram'])
    row('osc','X1 → U1 OSC','CONDITIONAL',{'high_margin_v':.9*vmin-2,'low_margin_v':.8-.4,'pin_capacitance_pf':10,'remaining_load_pf':50-10,'startup_max_ms':10},'Один вход GPU; в оставшийся бюджет 40 pF должны войти трасса, переходные отверстия и щуп. Ёмкость трасс здесь не извлечена. Запуск системы должен учитывать максимальное время старта генератора.',['oscillator','gpu'])
    for name in ['flash','eprom']:
        r=s[name];row(name+'-timing',name.upper()+' → U7: локальный бюджет чтения','CONDITIONAL',{'address_to_bus_ns':r['address_ns']+12,'ce_to_bus_ns':max(r['ce_ns']+12,40),'oe_to_rom_data_ns':r['oe_ns']},'Условия: адрес/CE/OE и направление U7 установлены согласно выбранному пути; добавлена задержка данных U7 12 ns, CE разрешает ROM и U7 параллельно. LS245 AC-пределы приведены только при 5 V/25 °C; полного worst-case по температуре нет. Интервал MEMR, turnaround, DIR setup, нагрузка ISA и задержка EROM не заданы. Период LCLK не равен бюджету чтения ROM через ISA.',[name,'ls245'])
    row('vdd-drop','Падение на R50 || R51 в питании VDD','REVIEW_REQUIRED',{'nominal_series_ohm':.5,'max_series_ohm':.5*(1+tol),'max_current_at_5v_for_4_75v_a':.25/(.5*(1+tol))},'При входных 4.75 V любая ненулевая нагрузка уменьшает напряжение VDD ниже 4.75 V. Ток именно этой ветви и его максимум не заданы; табличные ICC Cirrus при номинальных частотах не являются гарантированным максимальным током ветви. Измерять VDD у U1, а не только TP1.',['gpu','resistors'])
    row('dram-timing','DRAM -6: контрольные ограничения для проверки регистров','OPEN',{'ras_access_max_ns':60,'cas_access_max_ns':15,'row_cycle_min_ns':110,'ras_precharge_min_ns':40,'ras_pulse_min_ns':60,'ras_to_cas_min_ns':20,'ras_to_cas_max_ns':40,'refresh_period_ms':8},'Нет измеренного MCLK, полной раскладки программируемых интервалов BIOS по режимам и извлечённых задержек трасс. Одной маркировки «60 ns» недостаточно для закрытия таймингов. Проверить каждый режим/донор/частоту по таблицам Cirrus 7-25..7-28 и Samsung.',['dram','gpu'])
    fanout={}
    for name,result in configs.items():
        active={r['ref'] for r in result['rows'] if r['qty'] and r['ref']}|{'J0A1','J0B1','NT1'}|{s['ref'] for s in sch['symbols'] if s['ref'].startswith('TP')}
        fanout[name]=[]
        for net,pins in nets.items():
            if net in ['GND','VCC','VDD'] or net.startswith('unconnected-'):continue
            selected=[p for p in pins if p['ref'] in active]
            fanout[name].append({'net':net,'endpoints':selected,'input_count':sum(p['type']=='input' for p in selected),'bidirectional_count':sum(p['type'] in ['bidirectional','tri_state'] for p in selected),'electrical_status':'TOPOLOGY_ONLY'})
    paths=['engineering/electrical-limits.json','engineering/electrical.py','engineering/schematic-data.json','kicad/GD5434.kicad_sch','assembly/variants.json']+list({x['path'] for x in s.values()})
    report={'format':'543xvl-electrical-audit-1','revision':'005','status':'REVIEW_REQUIRED','physical_hardware_tested':False,'resistor_tolerance_with_tcr':tol,'conditions':c,'source_sha256':{p:sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},'sources':s,'calculations':rows,'fanout':fanout,'open_items':['R33 and MID pull-up HIGH margins under conservative LS38 leakage limits','GPU-to-DRAM noise margin and actual drive class','VDD rail drop and maximum branch current','Full ISA ROM / DRAM timing across temperature, BIOS modes and motherboard settings','Transmission-line effects, ground bounce, analogue VGA filter/load behaviour and complete power/thermal budget']}
    assert lowmax<.8 and highmin>2
    return report
def build():
    r=calculate();(HERE/'electrical.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    body='<section><h2>Есть незакрытые электрические запасы</h2><p>Расчётный аудит прототипа 005: REVIEW_REQUIRED. Положительный результат отдельной строки относится только к её условиям. Полная работоспособность, тайминги и готовность к серийному заказу не установлены.</p><p>Использованы производительские PDF из репозитория, точная топология KiCad и выбранные комплектации. Для резисторов принят суммарный допуск ±1.45% (1% начальный и 100 ppm/K × 45 K). Старение, падение в разъёмах и разводке, шум и тепловой режим требуют отдельных данных.</p></section>'
    for row in r['calculations']:
        body+='<section><span class="badge">'+row['status']+'</span><h2>'+html.escape(row['title'])+'</h2><table><tbody>'+''.join('<tr><td>'+html.escape(k)+'</td><td>'+f'{v:.6g}'+'</td></tr>' for k,v in row['values'].items())+'</tbody></table><p>'+html.escape(row['detail'])+'</p><p>'+ ' · '.join('<a href="https://github.com/adsdevdoo/543xVL/blob/main/'+r['sources'][s]['path']+'">'+html.escape(s)+' PDF, стр. '+','.join(map(str,r['sources'][s]['pages']))+'</a>' for s in row['sources'])+'</p></section>'
    body+='<section><h2>Полный отчёт и пересчёт</h2><p><a href="https://github.com/adsdevdoo/543xVL/blob/main/engineering/electrical.json">JSON с расчётами, цепями, условиями и SHA-256 источников</a>. Локальный пересчёт: <code>python engineering/electrical.py</code>. Список нагрузок содержит все активные конечные точки для DIP, PLCC и Flash; TOPOLOGY_ONLY не означает проверки электрических параметров каждой цепи.</p></section>'
    (HERE/'electrical.html').write_text(page('Электрический аудит',body),encoding='utf8',newline='\n')
    print('Electrical audit:',len(r['calculations']),'calculations; REVIEW_REQUIRED (explicit open margins)')
if __name__=='__main__':build()
