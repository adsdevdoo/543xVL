"""Reproducible, explicitly bounded DC/load/timing review from archived manufacturer data."""
from hashlib import sha256
import html
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'assembly'))
from generate import generate, SPEC
sys.path.insert(0,str(ROOT))
from engineering.build_web import page
from engineering.memory_loads import memory_loads
def calculate():
    limits=json.loads((HERE/'electrical-limits.json').read_text(encoding='utf8'));s=limits['sources'];c=limits['conditions'];vmin=c['supply_min_v'];vmax=c['supply_max_v']
    tol=c['resistor_initial_tolerance']+c['resistor_tcr_per_k']*max(abs(c['temperature_min_c']-c['resistor_reference_c']),abs(c['temperature_max_c']-c['resistor_reference_c']))
    sch=json.loads((HERE/'schematic-data.json').read_text(encoding='utf8'));nets=sch['nets']
    configs={name:generate(opts) for name,opts in [('dip',{}),('plcc',{'rom':'plcc'}),('flash',{'rom':'flash','dual_bios':True})]}
    parts={r['ref']:r for r in configs['flash']['rows'] if r['qty'] and r['ref']}
    expected={'R103':'10k','R104':'1k','R102':'1k','R33':'4.7k','R31':'4.7k','R35':'4.7k','R30':'100','R34':'100','R50':'0','R51':'0'}
    for ref,value in expected.items():
        if parts[ref]['value']!=value:raise ValueError('Re-audit changed component '+ref)
    assert parts['U10']['mpn']=='SN74LS38DR'
    assert all(parts[r]['mpn']=='KM416C256BJ-6' for r in ['U2','U3','U4','U5'])
    assert all(parts[r]['mpn']=='CRCW08054K70FKEAC' for r in ['R31','R33','R35'])
    assert all(parts[r]['mpn']=='CRCW0805100RFKEAC' for r in ['R30','R34'])
    def members(n):return {(p['ref'],p['pin']) for p in nets[n]}
    assert {('U8','1'),('R103','1'),('JP4','1')}<=members('/ROM_BANK')
    assert members('Net-(R33-Pad2)')=={('R33','2'),('U10','3'),('U10','4'),('U10','9')}
    for n in range(8):assert {('U8',str([11,12,13,15,16,17,18,19][n])),('U7',str(18-n))}<=members('/XD'+str(n))
    rows=[]
    def row(id,title,status,values,detail,sources):rows.append(dict(id=id,title=title,status=status,values=values,detail=detail,sources=sources))
    hi=10000*(1+tol);lo=10000*(1-tol);pull_hi=1000*(1+tol);pull_lo=1000*(1-tol);leak=s['flash']['input_leak_max_a']
    lowmax=(vmax/lo+leak)/(1/lo+1/pull_hi);lowmin=(vmin/hi-leak)/(1/hi+1/pull_lo);highmin=vmin-leak*hi
    row('bank-divider','A15 Flash: R103/R104 и JP4','PASS',{'low_min_v':lowmin,'low_max_v':lowmax,'low_margin_v':.8-lowmax,'high_min_v':highmin,'high_margin_v':highmin-2,'max_divider_ma':1000*vmax/(lo+pull_lo)},'Полная область 0..70 °C с начальным допуском и TCR резисторов; утечка A15 ±1 µA. Паразитные токи/загрязнение платы не включены.',['flash','resistors'])
    row('eprom-selector-current','Ограничение тока при ошибочной EPROM-комплектации','PASS',{'max_r104_current_ma':1000*vmax/pull_lo,'max_r104_power_mw':1000*vmax*vmax/pull_lo,'resistor_rating_mw':125},'Это проверка ограничения тока R104, а не разрешение сочетать EPROM с переключением банков.',['resistors'])
    row('led','D3/R102: консервативные верхние границы','CONDITIONAL',{'max_current_ma':1000*vmax/pull_lo,'max_r102_power_mw':1000*vmax*vmax/pull_lo,'max_led_power_mw':1000*vmax*vmax/(4*pull_lo)},'При VF≥0; для мощности LED максимум функции VF*(VCC−VF)/R. Пределы LED приведены при 25 °C, яркость и работа в горячем корпусе не подтверждены.',['led','resistors'])
    for name in ['flash','eprom']:
        r=s[name];buf=s['ls245'];row(name+'-data',('SST27SF512' if name=='flash' else 'M27C256B')+' → U7, один вход на XD0..7','PASS',{'high_margin_v':r['voh_min_v']-buf['vih_min_v'],'low_margin_v':buf['vil_max_v']-r['vol_max_v'],'high_load_ua':buf['iih_max_a']*1e6,'low_load_ma':buf['iil_max_a']*1e3,'dc_fanout_limit':int(min(r['voh_test_a']/buf['iih_max_a'],r['vol_test_a']/buf['iil_max_a']))},'DIP/PLCC взаимоисключающие; в каждом варианте на ROM-выходе один вход U7. Учтены паспортные уровни/токи, без запаса на шум и ёмкостную нагрузку.',[name,'ls245'])
    row('f260-gpu','U14.5 → U1.48 (/NOR)','PASS',{'high_margin_v':s['f260']['voh_min_v']-s['gpu']['vih_min_v'],'low_margin_v':s['gpu']['vil_max_v']-s['f260']['vol_max_v'],'input_high_ua':10,'input_low_ua_conservative':45,'gate_delay_max_ns':6.5},'Один вход GPU. Для LOW взят худший из опубликованных обычных и подтянутых входов. Задержка U14 гарантирована при указанной в PDF нагрузке; это не полный путь декодирования.',['f260','gpu'])
    row('erom','U1 EROM → U7 CE и выбранный ROM CE','PASS',{'max_high_load_ua':30,'max_low_load_ma':.21,'high_margin_v':.4,'low_margin_v':.3},'Худшая нагрузка из выбранных ROM: 10 µA + вход U7 20/200 µA. Использованы пределы стандартного выходного буфера Cirrus; динамическая нагрузка и временные интервалы проверяются отдельно.',['gpu','ls245','eprom','flash'])
    assert all(parts[r]['mpn']=='CRCW08056K80JNEAC' for r in ['R25','R32'])
    oc=s['ls38'];rp_hi=4700*(1+tol);rp_lo=4700*(1-tol)
    current=oc['off_leak_max_a']+2*oc['iih_max_a']
    row('R33-pullup','R33: внутренний выход LS38 → два входа LS38','PASS',
        {'high_lower_bound_v':vmin-rp_hi*current,'high_margin_vs_2v_v':vmin-rp_hi*current-2,
         'low_current_ma_upper':1000*(vmax/rp_lo+2*oc['iil_max_a']),
         'old_10k_high_lower_bound_v':vmin-10000*(1+tol)*current},
        '006: 4.7k вместо 10k. Учтены 250 µA off-leakage и два входа по 20 µA; ток LOW ниже 12 mA при VOL≤0.4 V. Это DC-проверка при оговорённых условиях, не измеренный фронт.',['ls38','resistors'])
    for ref,series,sense,pin in [('R31','R30','R25','15'),('R35','R34','R32','12')]:
        assert members('Net-(J1-Pad'+pin+')')=={('J1',pin),(series,'1'),(sense,'2'),('U13','6' if pin=='15' else '4')}
        rs_hi=100*(1+tol);sense_hi=6800*(1+s['strap_resistors']['tolerance_with_tcr']);gpu_leak=s['gpu']['input_leak_max_a']
        # Explicit external envelope: receiver leakage <=10 uA, VOL<=0.4 V,
        # and any external pull-up >=3.3k to 4.75..5.25 V. No device/cable attached to J2.
        leakage=oc['off_leak_max_a']+gpu_leak+s['esd']['reserved_leak_a']+10e-6
        high=vmin-rp_hi*leakage-rs_hi*(leakage-oc['off_leak_max_a'])-sense_hi*gpu_leak
        current_max=vmax/rp_lo+gpu_leak+s['esd']['reserved_leak_a']+10e-6
        external_low=.4+rs_hi*gpu_leak+sense_hi*gpu_leak
        local_current=vmax/rp_lo+vmax/3300+gpu_leak+20e-6
        local_low=.4+rs_hi*(vmax/3300+gpu_leak+20e-6)+sense_hi*gpu_leak
        row(ref+'-pullup',ref+' + '+series+': MID/DDC HIGH','CONDITIONAL',
            {'high_lower_bound_v':high,'high_margin_vs_2v_v':high-2,'card_external_sink_load_ma_upper':current_max*1000,'total_external_sink_ma_upper':(current_max+vmax/3300)*1000,
             'external_pullup_supply_min_v':4.75,'external_pullup_supply_max_v':5.25,'external_pullup_min_ohm':3300,
             'old_12k_unloaded_high_lower_bound_v':vmin-12000*(1+tol)*oc['off_leak_max_a']},
            '006: подтяжка 4.7k и последовательный резистор 100 Ω меняются вместе. Расчёт на входе GPU включает LS38, GPU, U13 и внешнюю утечку. Внешний профиль и ёмкость кабеля требуют проверки; в данном профиле J2 без подключённого устройства/кабеля. См. ELECTRICAL-006.md.',['ls38','gpu','esd','resistors','strap_resistors'])
        row(ref+'-return-low',series+': LOW от монитора и от LS38','CONDITIONAL',
            {'external_low_at_gpu_max_v':external_low,'local_low_at_gpu_max_v':local_low,
             'local_low_margin_v':.8-local_low,'ls38_sink_ma_upper':local_current*1000,
             'rejected_4k7_plus_1k_local_low_v':.4+1000*(1+tol)*(vmax/3300+gpu_leak+20e-6)+sense_hi*gpu_leak},
            'При внешнем VOL≤0.4 V и подтяжке не сильнее 3.3k к 4.75..5.25 V оба LOW ниже 0.8 V. Ток LS38 ниже 12 mA. Простой переход на 4.7k с прежними 1k не проходит этот профиль. Это не сертификация DDC/I2C и не разрешение конфликтующих push-pull выходов.',['ls38','gpu','resistors','strap_resistors'])
    # QC-A is a synthetic marking solely to select population rules; no donor is qualified.
    memory_variants={}
    pin_names=['VCC','DQ0','DQ1','DQ2','DQ3','VCC','DQ4','DQ5','DQ6','DQ7','NC','NC','/WE','/RAS','NC','A0','A1','A2','A3','VCC','VSS','A4','A5','A6','A7','A8','/OE','/UCAS','/LCAS','NC','DQ8','DQ9','DQ10','DQ11','VSS','DQ12','DQ13','DQ14','DQ15','VSS']
    for ref in ['U2','U3','U4','U5']:
        assert {p['pin']:p['function'] for ps in nets.values() for p in ps if p['ref']==ref}=={str(i+1):v for i,v in enumerate(pin_names)},ref
    for choice,source in [('samsung','dram'),('mosel','dram_mosel')]:
        d=s[source]
        loads={gpu:memory_loads(nets,generate({'dram':choice,'gpu':gpu,'gpu_mpn':'CL-GD'+gpu+'-QC-A'})['rows'],s['strap_resistors']['tolerance_with_tcr'],s['arrays']['tolerance_with_tcr'],d) for gpu in ['5430','5434','5440']}
        memory_variants[choice]={'mpn':SPEC['dram_options'][choice]['mpn'],'source':source,
            'qualification':'CANDIDATE_PRELIMINARY' if choice=='mosel' else 'UNTESTED',
            'pin_functions_verified_per_device':40,'devices':['U2','U3','U4','U5'],'pin_loads':loads}
        if choice=='mosel':
            drop=max(r['series_high_drop_max_v'] for rows in loads.values() for r in rows)
            row('mosel-dram-level','V53C16256SHK50: GPU → DRAM, только вариант mosel','CONDITIONAL',
                {'gpu_voh_min_v':s['gpu']['voh_min_v'],'dram_vih_min_v':d['vih_min_v'],
                 'static_high_margin_v':s['gpu']['voh_min_v']-d['vih_min_v'],
                 'worst_series_high_margin_v':s['gpu']['voh_min_v']-d['vih_min_v']-drop,
                 'worst_series_low_margin_v':d['vil_max_v']-s['gpu']['vol_max_v']-drop,
                 'max_control_pin_cap_pf':max(r['dram_pin_cap_pf'] for rows in loads.values() for r in rows)},
                'Все четыре SOJ-40 заменяются вместе; 40/40 функций выводов совпадают. По предварительной DC-таблице при 4.75..5.25 V и 0..70 °C получается около 0.399 V HIGH и 0.299 V LOW после 22 Ω. Это статический расчёт при принятии спецификации PDF, не подтверждение конкретной партии, фронтов или таймингов. Несогласованности документа перечислены в DRAM-OPTIONS.md.',['gpu',source,'arrays'])
        md=[r for rows in loads.values() for r in rows if r['signal'].startswith('MD')]
        load=s['gpu']['input_leak_max_a']+max(r['strap_high_load_ma_upper'] for r in md)/1000
        assert load<=d['voh_test_a'] and s['gpu']['input_leak_max_a']<=d['vol_test_a']
        row(choice+'-dram-read',SPEC['dram_options'][choice]['mpn']+' → GPU: чтение MD0..63','CONDITIONAL' if choice=='mosel' else 'PASS',
            {'high_margin_v':d['voh_min_v']-s['gpu']['vih_min_v'],'low_margin_v':s['gpu']['vil_max_v']-d['vol_max_v'],
             'high_load_ma_upper':load*1000,'voh_test_ma':d['voh_test_a']*1000},
            'Один вход GPU на MD; учтены установленные конфигурационные pull-down 6.8k ±5.9%. На MD нет последовательных 22 Ω. Запас относится к DC при условиях выбранного PDF; turnaround, ёмкость трасс и шум требуют проверки.'+(' Mosel остаётся кандидатом по предварительному документу.' if choice=='mosel' else ''),[source,'gpu','strap_resistors'])
    m=s['dram_mosel']
    assert vmin>=m['supply_min_v'] and vmax<=m['supply_max_v']
    for ref in ['U2','U3','U4','U5']:
        assert all((ref,str(pin)) in members('VCC') for pin in [1,6,20])
    row('mosel-supply','V53C16256SHK50: питание четырёх чипов','CONDITIONAL',
        {'local_supply_min_v':m['supply_min_v'],'local_supply_max_v':m['supply_max_v'],
         'active_quad_ma':4*m['active_current_max_a']*1000,'active_quad_input_w':4*m['active_current_max_a']*vmax,
         'page_quad_ma':4*m['fast_page_current_max_a']*1000,'page_quad_input_w':4*m['fast_page_current_max_a']*vmax,
         'ttl_standby_quad_ma':4*m['ttl_standby_max_a']*1000,'cmos_standby_quad_ma':4*m['cmos_standby_max_a']*1000},
        'Пересечение DC/AC условий: 4.75..5.25 V на выводах. Сумма пределов p.4 для grade 50; выходной ток исключён условиями PDF. Это не полный бюджет платы. DRAM питается от VCC, а не через R50/R51 GPU VDD. При источнике 4.75 V запас на дополнительное падение не гарантирован.',['dram_mosel'])
    row('mosel-page-rate','V53C16256SHK50: предел цикла страницы','OPEN',
        {'page_cycle_min_ns':m['page_cycle_min_ns'],'page_cycles_max_mhz':1000/m['page_cycle_min_ns'],
         'ras_access_used_ns':m['ras_access_max_ns'],'headline_discrepancy_ns':m['ras_access_max_ns']-50},
        '28 ns соответствует 35.714 млн циклов страницы/с, не 43 MHz и не допустимой частоте GPU MCLK. Используется 55 ns tRAC; tRCD=36 ns — опорный максимум для получения tRAC. Нужны все зависимости адреса/CAS/OE, refresh, setup/hold и задержки платы. Self-refresh не квалифицирован.',['dram_mosel','gpu'])
    memory=memory_variants['samsung']['pin_loads']
    row('dram-level','U1 → DRAM: pin-specific drive и запас HIGH','REVIEW_REQUIRED',
        {'gpu_voh_min_v':2.4,'dram_vih_min_v':2.4,'static_high_margin_v':0,'static_low_margin_v':.3,
         'worst_series_high_margin_v':-max(r['series_high_drop_max_v'] for rows in memory.values() for r in rows),'md_drive_ma':8,'ma_ras_cas_we_drive_ma':12},
        'Штатная Samsung KM416C256BJ-6 подходит и рекомендуется; замена не обязательна. Проверены Cirrus таблицы 1-4 и топология через R6-R13/RN1-RN3/RAS. VOH(min)=VIH(min)=2.4 V: положительный запас по худшим паспортным пределам не доказан. Это не означает несовместимость, выход GPU ровно 2.4 V или нулевой фактический запас. Исходная карта автора работала; измерения ревизии 007 ещё нужны. Mosel — экспериментальный вариант с отдельными условными расчётами.',['gpu','dram','arrays','strap_resistors'])
    row('osc','X1 → U1 OSC','CONDITIONAL',{'high_margin_v':.9*vmin-2,'low_margin_v':.8-.4,'pin_capacitance_pf':10,'remaining_load_pf':50-10,'startup_max_ms':10},'Один вход GPU; в оставшийся бюджет 40 pF должны войти трасса, переходные отверстия и щуп. Ёмкость трасс здесь не извлечена. Запуск системы должен учитывать максимальное время старта генератора.',['oscillator','gpu'])
    for name in ['flash','eprom']:
        r=s[name];row(name+'-timing',name.upper()+' → U7: локальный бюджет чтения','CONDITIONAL',{'address_to_bus_ns':r['address_ns']+12,'ce_to_bus_ns':max(r['ce_ns']+12,40),'oe_to_rom_data_ns':r['oe_ns']},'Условия: адрес/CE/OE и направление U7 установлены согласно выбранному пути; добавлена задержка данных U7 12 ns, CE разрешает ROM и U7 параллельно. LS245 AC-пределы приведены только при 5 V/25 °C; полного worst-case по температуре нет. Интервал MEMR, turnaround, DIR setup, нагрузка ISA и задержка EROM не заданы. Период LCLK не равен бюджету чтения ROM через ISA.',[name,'ls245'])
    assert members('VDD') >= {('R50','2'),('R51','2'),*[('U1',str(n)) for n in [1,64,83,121,146,178]]}
    for ref in ['R50','R51']:assert parts[ref]['mpn']=='CRCW12060000Z0EAHP'
    max_series=s['hp_jumper']['max_resistance_ohm']/2
    row('vdd-drop','VDD: R50 || R51 заменены на HP-перемычки','CONDITIONAL',
        {'nominal_series_ohm':0,'max_series_ohm':max_series,'old_nominal_series_ohm':.5,
         'drop_at_0_5a_v':.5*max_series,'drop_at_1a_v':max_series,
         'old_drop_at_0_5a_v':.25,'min_feed_at_1a_excluding_pcb_v':4.75+max_series},
        '006: обе перемычки CRCW12060000Z0EAHP, ≤5 mΩ каждая, пара ≤2.5 mΩ. При 0.5 A падение компонента ≤1.25 mV вместо номинальных 250 mV. 0.5/1 A — расчётные сценарии, не измеренный максимум. Не учитываются дорожки, контакты, старение и неуказанный TCR перемычки. AVDD-цепи и C40-C45 сохранены. Измерять VDD на выводе 1 C40 относительно местной земли: требуется 4.75..5.25 V с учётом пульсаций, а не только напряжение TP1.',['gpu','hp_jumper'])
    row('dram-timing','DRAM -6: контрольные ограничения для проверки регистров','OPEN',{'ras_access_max_ns':60,'cas_access_max_ns':15,'row_cycle_min_ns':110,'ras_precharge_min_ns':40,'ras_pulse_min_ns':60,'ras_to_cas_min_ns':20,'ras_to_cas_max_ns':40,'refresh_period_ms':8},'Нет измеренного MCLK, полной раскладки программируемых интервалов BIOS по режимам и извлечённых задержек трасс. Одной маркировки «60 ns» недостаточно для закрытия таймингов. Проверить каждый режим/донор/частоту по таблицам Cirrus 7-25..7-28 и Samsung.',['dram','gpu'])
    row('mosel-dram-timing','V53C16256SHK50: ограничения AC, вариант mosel','OPEN',
        {k:s['dram_mosel'][k] for k in ['ras_access_max_ns','cas_access_max_ns','row_cycle_min_ns','ras_precharge_min_ns','ras_pulse_min_ns','ras_to_cas_min_ns','ras_to_cas_reference_max_ns','refresh_ms']},
        'Использовано tRAC=55 ns из подробной таблицы p.5, несмотря на 50 ns на титуле. Refresh 512/8 ms. Меньшее tRAC не доказывает весь цикл: нужны интервалы BIOS, setup/hold, CAS-precharge, turnaround и проверка выхода из self-refresh. Предварительный PDF содержит противоречивые строки; подтверждение партии и физических сигналов обязательно.',['dram_mosel','gpu'])
    fanout={}
    for name,result in configs.items():
        active={r['ref'] for r in result['rows'] if r['qty'] and r['ref']}|{'J0A1','J0B1','NT1'}|{s['ref'] for s in sch['symbols'] if s['ref'].startswith('TP')}
        fanout[name]=[]
        for net,pins in nets.items():
            if net in ['GND','VCC','VDD'] or net.startswith('unconnected-'):continue
            selected=[p for p in pins if p['ref'] in active]
            fanout[name].append({'net':net,'endpoints':selected,'input_count':sum(p['type']=='input' for p in selected),'bidirectional_count':sum(p['type'] in ['bidirectional','tri_state'] for p in selected),'electrical_status':'TOPOLOGY_ONLY'})
    paths=['engineering/DRAM-OPTIONS.md','engineering/electrical-limits.json','engineering/electrical.py','engineering/memory_loads.py','gerber/543xVL-007.csv','engineering/schematic-data.json','kicad/GD5434.kicad_sch','assembly/variants.json']+list({x['path'] for x in s.values()})
    report={'format':'543xvl-electrical-audit-1','revision':'007','status':'REVIEW_REQUIRED','physical_hardware_tested':False,'resistor_tolerance_with_tcr':tol,'conditions':c,'source_sha256':{p:sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},'sources':s,'calculations':rows,'fanout':fanout,'memory_pin_loads':memory,'open_items':['MID external device/cable profile, rise times and shared J2 operation','GPU-to-DRAM noise margin and timing at actual pins','Measured VDD range/ripple, PCB/contact IR drop and maximum branch current','Full ISA ROM / DRAM timing across temperature, BIOS modes and motherboard settings','Transmission-line effects, ground bounce, analogue VGA filter/load behaviour and complete power/thermal budget']}
    report['memory_variants']=memory_variants
    assert lowmax<.8 and highmin>2
    return report
def build():
    r=calculate();(HERE/'electrical.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    body='<section><h2>Штатная Samsung подходит</h2><p><strong>Четыре KM416C256BJ-6 — рекомендуемый штатный вариант; замена не обязательна.</strong> Исходная карта автора работала с этой памятью. Сравнение худших паспортных HIGH-пределов не доказывает несовместимость и не измеряет реальный запас. Физические испытания нашей ревизии 007 ещё не проведены. Mosel остаётся экспериментальным вариантом.</p></section><section><h2>Есть незакрытые электрические запасы</h2><p>Расчётный аудит прототипа 007: REVIEW_REQUIRED. Положительный результат отдельной строки относится только к её условиям. Полная работоспособность, тайминги и готовность к серийному заказу не установлены.</p><p>Использованы производительские PDF из репозитория, точная топология KiCad и выбранные комплектации. Новые 0805 F/K: допуск ±1.45%; 6.8k J/N: ±5.9%; массивы 22 Ω: ±1.9% с TCR. Для HP-перемычек используется предел сопротивления, без выдуманного TCR. Старение, падение в разъёмах и разводке, шум и тепловой режим требуют отдельных данных.</p></section>'
    for row in r['calculations']:
        body+='<section><span class="badge">'+row['status']+'</span><h2>'+html.escape(row['title'])+'</h2><table><tbody>'+''.join('<tr><td>'+html.escape(k)+'</td><td>'+f'{v:.6g}'+'</td></tr>' for k,v in row['values'].items())+'</tbody></table><p>'+html.escape(row['detail'])+'</p><p>'+ ' · '.join('<a href="https://github.com/adsdevdoo/543xVL/blob/main/'+r['sources'][s]['path']+'">'+html.escape(s)+' PDF, стр. '+','.join(map(str,r['sources'][s]['pages']))+'</a>' for s in row['sources'])+'</p></section>'
    body+='<section><h2>Полный отчёт и пересчёт</h2><p><a href="https://github.com/adsdevdoo/543xVL/blob/main/engineering/electrical.json">JSON с расчётами, цепями, условиями и SHA-256 источников</a>. Локальный пересчёт: <code>python engineering/electrical.py</code>. Список нагрузок содержит все активные конечные точки для DIP, PLCC и Flash; TOPOLOGY_ONLY не означает проверки электрических параметров каждой цепи.</p></section>'
    (HERE/'electrical.html').write_text(page('Электрический аудит',body),encoding='utf8',newline='\n')
    print('Electrical audit:',len(r['calculations']),'calculations; REVIEW_REQUIRED (explicit open margins)')
if __name__=='__main__':build()
