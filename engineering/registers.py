"""Build the offline Cirrus readback decoder from documented register definitions."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engineering.build_web import page

def build():
    body='''<section><p>Сохраните <code>DIAG543X REGS &gt; REGS.TXT</code> в DOS и откройте журнал здесь. Файл не отправляется на сервер. Команда читает только разрешённые регистры поддерживаемого чипа и восстанавливает разблокировку/индексы; редактора частот нет.</p><p><strong>Штатная Samsung KM416C256BJ-6 подходит; замена не обязательна.</strong> Декодер объясняет текущие настройки, а не выдаёт разрешение на разгон или заключение об испытании платы.</p><p>Источники: <a href="https://github.com/adsdevdoo/543xVL/blob/main/datasheets/cirrus/Alpine-Technical-1995.pdf">Cirrus Alpine Technical Reference</a>, PDF pp. 200, 249–250, 256–257, 265–266, 462, 466; Samsung KM416C256B-6. Параметры старого справочника нужно сопоставлять с маркировкой и ревизией GPU.</p></section>
<section><label for="reg-file">Журнал REGS.TXT</label><input id="reg-file" type="file" accept=".txt,.TXT"><label for="dump">Или вставьте полный журнал</label><textarea id="dump" spellcheck="false"></textarea><div class="grid"><div><label for="gpu-model">Маркировка GPU</label><select id="gpu-model"><option value="auto">По CR27; GD5430/5440 не различаются</option><option value="5430">CL-GD5430</option><option value="5434">CL-GD5434</option><option value="5440">CL-GD5440</option></select></div><div><label for="hfreq">Частота строк, кГц (необязательно)</label><input id="hfreq" type="number" min="1" max="200" step="any" placeholder="Оставьте пустым, если неизвестна"></div></div><button id="decode">Расшифровать</button><button id="reg-export" disabled>Скачать JSON</button><p id="reg-status" role="status">Снимок не загружен</p><div id="reg-readable" style="overflow:auto"></div><pre id="reg-output"></pre></section>'''
    scripts='\n'.join((ROOT/'engineering'/n).read_text(encoding='utf-8') for n in ['register-engine.js','register-app.js'])
    (ROOT/'engineering/registers.html').write_text(page('Регистры и тайминги Cirrus',body,'<script>'+scripts+'</script>'),encoding='utf-8',newline='\n')
if __name__=='__main__':build()
