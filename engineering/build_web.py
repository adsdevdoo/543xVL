"""Compile standalone engineering tools from checked project data."""
import base64
import json
from pathlib import Path
import re
from hashlib import sha256
import html
ROOT=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve().parent
def json_text(value):return json.dumps(value,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def page(title,body,scripts=''):
    return '<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+' · 543xVL</title><style>'+ (HERE/'style.css').read_text(encoding='utf8')+'</style><header><a href="https://adsdevdoo.github.io/543xVL/">543xVL · инструменты проекта</a><h1>'+title+'</h1><span class="badge">PCB 007 · tools 1.6.0</span></header><main>'+body+'</main>'+scripts+'</html>'
def build_schematic():
    raw=(HERE/'schematic.svg').read_text(encoding='utf8');raw=raw[raw.index('<svg'):]
    raw=re.sub(r'<svg\s','<svg id="schematic" class="schematic" aria-label="Электрическая схема" ',raw,count=1)
    data=json.loads((HERE/'schematic-data.json').read_text(encoding='utf8'))
    body='''<section><p>Схема и плата связаны по позиционным обозначениям и выводам из netlist KiCad. Нажмите компонент или вывод в любом виде. Подсветка включает проектные DNP; она не подтверждает электрическую непрерывность реальной платы.</p><div class="row"><div><label for="reference">Компонент</label><input id="reference" list="refs" placeholder="U8"><datalist id="refs"></datalist><button id="find-ref">Найти компонент</button></div><div><label for="net">Цепь</label><input id="net" list="nets" placeholder="ROM_BANK"><datalist id="nets"></datalist><button id="find-net">Найти цепь</button></div></div><p id="selection" role="status"></p><div id="endpoints"></div></section><section><h2>Электрическая схема</h2><p>Колесо — масштаб, перетаскивание — перемещение.</p><div class="toolbar"><button id="fit">Вся схема</button><button id="clear">Снять подсветку цепи</button></div>'''+raw+'''</section><section><h2>Монтажная карта</h2><iframe id="pcb" title="Связанная монтажная карта"></iframe></section>'''
    scripts='<script type="application/json" id="data">'+json_text(data)+'</script><script type="application/octet-stream" id="board-html">'+base64.b64encode((ROOT/'assembly/assembly.html').read_bytes()).decode()+'</script><script>'+(HERE/'schematic-app.js').read_text(encoding='utf8')+'</script>'
    (HERE/'schematic.html').write_text(page('Схема ↔ плата',body,scripts),encoding='utf8',newline='\n')
def build_rom():
    known={sha256((ROOT/('rom/rebuilt/alpine-1.10b-'+v+'.bin')).read_bytes()).hexdigest():'Alpine 1.10B · '+v.upper()+' · оригинальная сборка проекта' for v in ['pci','vlb']}
    body='''<section><p>Все файлы обрабатываются в этом браузере и никуда не отправляются. Проверка checksum подтверждает структуру образа, а пригодность для конкретной платы устанавливается отдельно. Неизвестный ROM не исправляется автоматически.</p><p>Для проверки программатора выберите в A записанный образ, в B полный readback того же чипа. Сравнение учитывает весь файл, включая второй банк и длину.</p></section><div class="grid"><section><h2>A · исходный образ</h2><label for="a">BIN, 32 или 64 KiB</label><input id="a" type="file" accept=".bin,.BIN"><pre id="a-report">Файл не выбран</pre></section><section><h2>B · второй образ / readback</h2><label for="b">BIN, 32 или 64 KiB</label><input id="b" type="file" accept=".bin,.BIN"><pre id="b-report">Файл не выбран</pre></section></div><section><h2>Побайтное сравнение</h2><button id="compare">Сравнить A и B</button><button id="diff-export" disabled>Скачать полный JSON</button><pre id="comparison"></pre></section><div class="grid"><section><h2>Извлечь банк 32 KiB</h2><label for="bank-index">Банк файла A</label><select id="bank-index"><option value="0">0 · 0x0000–0x7FFF</option><option value="1">1 · 0x8000–0xFFFF</option></select><p>Экспорт разрешён только при корректном заголовке, длине и checksum выбранного банка.</p><button id="extract">Скачать банк</button></section><section><h2>Собрать Flash 64 KiB</h2><p>A → банк 0; B → банк 1. Каждый вход должен быть самостоятельным корректным образом 32 KiB.</p><label><input type="checkbox" id="duplicate" checked> Продублировать A в оба банка</label><button id="pack">Скачать flash-64k.bin</button><p>JP4 замкнут: банк 0. JP4 снят: банк 1. Программирование SST27SF512 выполняется вне платы.</p></section></div><section><p id="status" class="status" role="status">Готов к работе без подключения к сети.</p></section>'''
    scripts='<script type="application/json" id="known">'+json_text(known)+'</script><script>'+(HERE/'rom-engine.js').read_text(encoding='utf8')+'\n'+(HERE/'rom-app.js').read_text(encoding='utf8')+'</script>'
    (HERE/'rom.html').write_text(page('Инспектор ROM',body,scripts),encoding='utf8',newline='\n')
def build_wizard():
    data=json.loads((HERE/'troubleshooting.json').read_text(encoding='utf8'))
    schematic=json.loads((HERE/'schematic-data.json').read_text(encoding='utf8'));refs={s['ref'] for s in schematic['symbols']}
    for s in data['steps'].values():
        assert s['ref'] in refs
        if s.get('net'):assert s['net'] in schematic['nets'],s['net']
    template=json.loads((ROOT/'testing/passport-template.json').read_text())
    assert all(s['check'] in {c['id'] for c in template['checks']} for s in data['steps'].values())
    body='''<section><p>Мастер помогает спланировать диагностику. Без реальной платы все шаги остаются «Не проверено». При работе с платой сначала выполните проверки без питания; перемычки, микросхемы и кабели меняйте после выключения.</p><label for="scenario">Симптом</label><select id="scenario"></select></section><section><span id="phase" class="badge"></span><h2 id="step-title"></h2><p id="instruction"></p><p><a id="probe" target="_blank" rel="noopener"></a></p><p><a href="rom.html" target="_blank" rel="noopener">Инспектор ROM</a> · <a href="electrical.html" target="_blank" rel="noopener">Расчётный аудит</a></p><label for="answer">Наблюдение</label><select id="answer"><option value="NOT_RUN">Не проверено</option><option value="EXPECTED">Наблюдение соответствует ожидаемому</option><option value="DEVIATION">Есть отклонение</option><option value="UNCERTAIN">Недостаточно данных</option></select><label for="note">Фактическое измерение, условия и пояснение</label><textarea id="note" placeholder="Пока не измерено"></textarea><p id="advice"></p><button id="previous">← Назад</button><button id="next">Следующий шаг →</button></section><section><h2>Сохранить наблюдения</h2><p>JSON наблюдений — отдельный журнал. Для переноса в паспорт можно загрузить существующий паспорт или начать с пустого. Мастер дописывает заметки, сохраняет статусы проверок и вложения, а при добавлении наблюдений устанавливает IN_PROGRESS. Оценку PASS делает проверяющий в редакторе паспорта.</p><label for="import">Существующий паспорт (необязательно)</label><input id="import" type="file" accept=".json"><button id="export-observations">Скачать журнал</button><button id="export-passport">Скачать паспорт с заметками</button><p id="status" class="status" role="status">Наблюдений пока нет.</p></section>'''
    scripts=''.join('<script type="application/json" id="'+k+'">'+json_text(v)+'</script>' for k,v in [('data',data),('passport-template',template),('spec',json.loads((ROOT/'assembly/variants.json').read_text()))])
    scripts+='<script>'+(ROOT/'assembly/engine.js').read_text(encoding='utf8')+'\n'+(ROOT/'testing/web_engine.js').read_text(encoding='utf8')+'\n'+(HERE/'wizard-app.js').read_text(encoding='utf8')+'</script>'
    (HERE/'troubleshooting.html').write_text(page('Мастер диагностики',body,scripts),encoding='utf8',newline='\n')
def build_emulator():
    report=json.loads((ROOT/'emulator/evidence/results.json').read_text())
    body='<section><h2>'+report['status']+' · две модели Cirrus VLB</h2><p>86Box 6.0 build 9001 · AMI SiS471 · i486DX2/66 · 16 MiB RAM · FreeDOS 1.4. В каждом адаптере 2 MiB видеопамяти. Использован неизменённый VLB ROM из оригинальных исходников Alpine 1.10B.</p><p>Проверена программная работа BIOS и DIAG543X 1.3 в модели эмулятора. Это не испытание разводки, аналогового VGA, уровней сигналов, частотного запаса или конкретного экземпляра карты.</p></section>'
    for run in report['runs']:
        body+='<section><h2>'+run['card']+' · '+run['status']+'</h2><table><tr><th>Команда</th><th>DOS</th><th>Ошибок</th><th>BIOS ticks</th></tr>'
        for name,r in run['commands'].items():body+='<tr><td>'+name+'</td><td>'+str(r['summary']['exit_code'])+'</td><td>'+str(r['summary']['mismatching_words'])+'</td><td>'+str(r['summary']['bios_ticks'])+'</td></tr>'
        body+='</table>'
        for name in run['commands']:
            log=(ROOT/'emulator/evidence'/(run['card'].split()[0].lower()+'-vlb')/(name.lower()+'.txt')).read_text(encoding='cp437')
            body+='<details><summary>'+name+' · исходный лог</summary><pre>'+html.escape(log)+'</pre></details>'
        body+='</section>'
    body+='<section><h2>Найденная и исправленная ошибка диагностики</h2><p>DIAG543X 1.2 считал, что VBE 101h позволяет адресовать всю заявленную память. Alpine 1.10B в этом режиме использует 8-битный банк с шагом 4 KiB: адреса выше 1 MiB возвращались в начало. Версия 1.3 сверяет установленный банк через VBE 4F05h и при усечении выбирает режим 107h с шагом 16 KiB. На обеих моделях AUTO и DEEP теперь проверяют все 2 MiB без ошибок; оригинальные ROM не изменены.</p><p><a href="https://github.com/adsdevdoo/543xVL/blob/main/emulator/README.md">Повторить стенд, зависимости и ограничения</a> · <a href="https://github.com/adsdevdoo/543xVL/blob/main/emulator/evidence/results.json">Хеши и машинный отчёт</a></p></section>'
    (HERE/'emulator.html').write_text(page('Стенд BIOS в 86Box',body),encoding='utf8',newline='\n')
if __name__=='__main__':build_schematic();build_rom();build_wizard();build_emulator()
