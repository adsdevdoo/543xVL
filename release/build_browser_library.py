"""Build a hash-pinned pool of shared kit files and every unique population stencil."""
import argparse
from hashlib import sha256
import itertools
import json
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from bundle import build,ROOT,json_bytes
from stencil import stencil_files
from generate import generate,SPEC
sys.path.insert(0,str(ROOT))
from engineering.build_web import page,json_text
def library(output):
    output.mkdir(parents=True,exist_ok=True)
    pool={};stencils={};objects={};documents={'dw':{},'ns':{}}
    def put(content):
        h=sha256(content).hexdigest();objects[h]=content;return h
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/'base.zip';base_manifest=build({},path)
        with ZipFile(path) as z:
            for name in z.namelist():
                if name not in ['MANIFEST.json','SHA256SUMS']:pool['base/'+name]=z.read(name)
        # Python rewrites Markdown links to files actually present in the kit.
        # The alternate Gerber changes local/remote links in ordering documents.
        alternate=Path(temp)/'ns.zip';build({'u7':'ns'},alternate)
        with ZipFile(alternate) as z:
            for name in z.namelist():
                if name.endswith('.md') and name!='START-HERE.md' and z.read(name)!=pool['base/'+name]:
                    documents['ns'][name]=put(z.read(name))
    # GPU selects the RAS0/RAS1 SMD strap. Through-hole J2/socket and board
    # quantity and DRAM choice do not affect paste; all seven population fields below do.
    fields=['gpu','rom','u7','dual_bios','bank_select','eeprom','led']
    for gpu,rom,u7,dual,selector,eeprom,led in itertools.product(['5430','5434','5440'],['dip','plcc','flash'],['dw','ns'],[False,True],['jumper'],[False,True],[False,True]):
        try:r=generate(dict(gpu=gpu,gpu_mpn='CL-GD'+gpu+'-QC-B',rom=rom,u7=u7,dual_bios=dual,bank_select=selector,eeprom=eeprom,led=led))
        except ValueError:continue
        c=r['configuration'];key='|'.join(str(int(c[k])) if type(c[k]) is bool else c[k] for k in fields)
        files=stencil_files(r);stencils[key]={name:put(content) for name,content in files.items()}
    for u7 in ['DW','NS']:pool['gerber/543xVL-007-U7-'+u7+'.zip']=(ROOT/('gerber/543xVL-007-U7-'+u7+'.zip')).read_bytes()
    for h,b in objects.items():pool['objects/'+h]=b
    recipe={'format':'543xvl-kit-library-1','tooling_version':'1.8.0','stencil_fields':fields,'stencils':stencils,'document_variants':documents,'base_manifest':base_manifest,'start_template':(ROOT/'release/start-here.md').read_text(encoding='utf8')}
    recipe['files']={n:{'sha256':sha256(b).hexdigest(),'bytes':len(b)} for n,b in sorted(pool.items())}
    pool['LIBRARY.json']=json_bytes(recipe)
    archive=output/'kit-library.zip'
    with ZipFile(archive,'w',ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(pool.items()):
            info=ZipInfo(n,(2026,12,13,0,0,0));info.compress_type=ZIP_DEFLATED;info.external_attr=0o100744<<16;z.writestr(info,b)
    meta={'sha256':sha256(archive.read_bytes()).hexdigest(),'bytes':archive.stat().st_size,'files':len(pool),'stencil_choices':len(stencils)}
    (output/'kit-library.json').write_text(json.dumps(meta,indent=2)+'\n')
    data=json.loads((ROOT/'assembly/board-data.json').read_text(encoding='utf8'))
    body='''<section><p>Полный комплект для выбранной сборки: BOM, ROM, Gerber, трафарет без DNP, документы, монтажная карта и пустой паспорт. Правила комплектации общие с Python. Этот комплект относится к прототипу 007; <a href="electrical.html">электрический аудит содержит незакрытые запасы</a>.</p><p>Сначала загрузите библиотеку проверенных файлов (около __MIB__ MiB). Она остаётся в памяти браузера. Для работы без сети сохраните эту страницу и <a href="kit-library.zip" download>kit-library.zip</a>, затем откройте ZIP через поле ниже. Файлы ROM не отправляются на сервер.</p><button id="fetch-library">Загрузить библиотеку с сайта</button><label for="library-file">Или выбрать сохранённый kit-library.zip</label><input id="library-file" type="file" accept=".zip"><p id="library-status">Библиотека ещё не загружена.</p></section><section><h2>Комплектация</h2><p>Рекомендуются четыре штатных Samsung KM416C256BJ-6: они подходят, замена не обязательна. Mosel — экспериментальный вариант, а не подтверждённое улучшение.</p><div class="grid" id="fields"></div><pre id="preview"></pre><details><summary>Собственные ROM (необязательно)</summary><p>Только корректные образы 32 KiB. Пустые поля используют штатный VLB ROM; отдельный банк 1 разрешён только для Flash с двумя банками.</p><label for="bank0">Банк 0</label><input id="bank0" type="file" accept=".bin,.BIN"><label for="bank1">Банк 1</label><input id="bank1" type="file" accept=".bin,.BIN"></details><button id="generate" disabled>Собрать и скачать полный ZIP</button><p id="status" class="status" role="status"></p></section>'''.replace('__MIB__',f'{meta["bytes"]/1024/1024:.1f}')
    payload={'library':meta,'spec':data['spec'],'parts':data['parts']}
    code='\n'.join((ROOT/name).read_text(encoding='utf8') for name in ['assembly/engine.js','assembly/placement-engine.js','engineering/rom-engine.js','engineering/zip.js','engineering/kit-engine.js','engineering/kit-app.js'])
    script='<script type="application/json" id="data">'+json_text(payload)+'</script><script>'+code.replace('</script','<\\/script')+'</script>'
    (output/'kit.html').write_text(page('Генератор полного комплекта',body,script),encoding='utf8',newline='\n')
    print('Browser kit library:',meta)
    return meta
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=ROOT/'release/generated/browser-kit');a=p.parse_args();library(a.output)
