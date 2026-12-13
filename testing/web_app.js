(()=>{
  'use strict';
  const seed=JSON.parse(document.getElementById('passport-data').textContent),$=id=>document.getElementById(id);
  let p=structuredClone(seed.template),urls=[];
  const node=(tag,text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;};
  const status=(s,bad=false)=>{$('status').textContent=s;$('status').className=bad?'error':'';};
  const guard=fn=>async(...args)=>{try{await fn(...args);}catch(e){status(e.message,true);}};
  function input(parent,label,obj,key,values){
    const l=node('label',label),f=node(values?'select':'input');f.dataset.field=key;
    if(values)for(const v of values){const o=node('option',v);o.value=v;f.append(o);}else f.type='text';
    f.value=obj[key]||'';f.oninput=()=>{obj[key]=f.value;};l.append(f);parent.append(l);return f;
  }
  function render(){
    urls.forEach(URL.revokeObjectURL);urls=[];
    for(const id of ['identity','hardware','jumpers','checks','logs','attachments'])$(id).replaceChildren();
    for(const [k,label]of Object.entries({board_id:'Экземпляр',date:'Дата',operator:'Проверяющий',review_notes:'Заключение'}))input($('identity'),label,p,k);
    input($('identity'),'Состояние',p,'qualification',['UNTESTED','IN_PROGRESS','REVIEWED']);
    $('configuration').textContent=JSON.stringify(p.configuration,null,2);
    for(const key of Object.keys(seed.template.hardware))input($('hardware'),key,p.hardware,key);
    for(const key of Object.keys(seed.template.jumpers))input($('jumpers'),key,p.jumpers,key);
    for(const key of ['0','1'])input($('jumpers'),'SHA-256 банка '+key,p.rom_banks_sha256,key);
    for(const c of p.checks){
      const card=node('article');card.append(node('h3',c.id+' · '+c.phase),node('p',c.procedure),node('small',c.acceptance));
      input(card,'Результат',c,'status',['NOT_RUN','PASS','FAIL','SKIP']);input(card,'Измерено',c,'measured');input(card,'Примечания',c,'notes');
      const linked=(p.attachments||[]).filter(a=>a.check_id===c.id);if(linked.length)card.append(node('p','Материалы: '+linked.map(a=>a.name).join(', ')));
      $('checks').append(card);
    }
    for(const [i,d]of p.diagnostics.entries()){
      const card=node('article');card.append(node('h3',`${d.file} · ${d.environment} · банк ${d.bank}`),node('p',`Код ${d.report.summary.exit_code}; ошибок ${d.report.summary.mismatching_words}; ~${d.report.summary.elapsed_seconds_approx} с`));
      for(const [title,values,key]of [['По банкам',d.report.bank_errors||[],'bank'],['По битам',d.report.bit_errors||[],'bit']]){
        if(values.length){card.append(node('h4',title));const max=Math.max(...values.map(x=>x.errors));for(const v of values){const line=node('div',`${v.test} ${v[key]}: ${v.errors} `),bar=node('meter');bar.max=max;bar.value=v.errors;line.append(bar);card.append(line);}}
      }
      const remove=node('button','Удалить лог');remove.onclick=()=>{p.diagnostics.splice(i,1);render();};card.append(remove);$('logs').append(card);
    }
    for(const [i,a]of (p.attachments||[]).entries()){
      const card=node('article');card.append(node('h3',a.name+' · '+a.check_id));
      const url=URL.createObjectURL(new Blob([Passport.bytes64(a.data_base64)],{type:a.mime}));urls.push(url);
      if(a.mime.startsWith('image/')){const img=node('img');img.src=url;img.alt=a.name;card.append(img);}
      const link=node('a','Открыть материал');link.href=url;link.target='_blank';link.rel='noopener';card.append(link);
      const remove=node('button','Удалить материал');remove.onclick=()=>{p.attachments.splice(i,1);for(const c of p.checks)c.evidence=c.evidence.filter(x=>x!==a.id);render();};card.append(remove);$('attachments').append(card);
    }
  }
  function download(name,text){const url=URL.createObjectURL(new Blob([text],{type:'application/json'})),a=node('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),5000);}
  $('save').onclick=guard(async()=>{await Passport.validate(p,seed.template,seed.spec);download('543xVL-passport-'+(p.board_id||'blank').replace(/[^a-z0-9_-]/gi,'_')+'.json',JSON.stringify(p,null,2));status('Паспорт проверен и сохранён. REVIEWED означает рассмотрен, а не автоматически исправен.');});
  $('validate').onclick=guard(async()=>{await Passport.validate(p,seed.template,seed.spec);status('Структура и хеши верны. Физические результаты задаёт проверяющий.');});
  $('print').onclick=()=>window.print();
  $('load').onchange=guard(async e=>{const f=e.target.files[0];if(!f)return;if(f.size>60*1024*1024)throw Error('Паспорт больше 60 MiB');const next=JSON.parse(await f.text());await Passport.validate(next,seed.template,seed.spec);p=next;render();status('Паспорт загружен');e.target.value='';});
  $('load-config').onchange=guard(async e=>{const f=e.target.files[0];if(!f)return;const raw=JSON.parse(await f.text());p.configuration=Assembly.normalize(seed.spec,raw.configuration||raw);render();status('Комплектация загружена; перепроверьте результаты после изменения деталей');e.target.value='';});
  $('log-file').onchange=guard(async e=>{const f=e.target.files[0];if(!f)return;if(f.size>2*1024*1024)throw Error('Лог больше 2 MiB');const b=new Uint8Array(await f.arrayBuffer()),sha256=await Passport.digest(b),report=Passport.parse(new TextDecoder('windows-1252').decode(b));
    const entry={file:'evidence/'+sha256.slice(0,16)+'-'+f.name,sha256,bank:Number($('bank').value),environment:$('environment').value,report,data_base64:Passport.base64(b)};
    if(!p.diagnostics.some(d=>d.sha256===sha256&&d.bank===entry.bank&&d.environment===entry.environment))p.diagnostics.push(entry);
    render();status('Лог прикреплён; статусы проверок не изменены');e.target.value='';});
  $('attachment-file').onchange=guard(async e=>{const f=e.target.files[0];if(!f)return;if(f.size>10*1024*1024||!['image/png','image/jpeg','image/webp','application/pdf'].includes(f.type))throw Error('Допустимы PNG/JPEG/WebP/PDF до 10 MiB');
    const b=new Uint8Array(await f.arrayBuffer()),sha256=await Passport.digest(b),check_id=$('check-target').value,id=check_id+':'+sha256;
    p.attachments??=[];if(!p.attachments.some(a=>a.id===id))p.attachments.push({id,name:f.name,mime:f.type,sha256,check_id,data_base64:Passport.base64(b)});
    const c=p.checks.find(c=>c.id===check_id);if(!c.evidence.includes(id))c.evidence.push(id);render();status('Материал встроен в паспорт; сохраните JSON');e.target.value='';});
  for(const c of p.checks){const o=node('option',c.id);o.value=c.id;$('check-target').append(o);}render();
})();
