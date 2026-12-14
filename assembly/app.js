(function () {
  'use strict';
  const data=JSON.parse(document.getElementById('assembly-data').textContent), $=id=>document.getElementById(id);
  const ns='http://www.w3.org/2000/svg', svg=$('board'), full=data.bounds;
  let selectedNet='';
  let probing=false;
  function probe(kind,value){if(!probing&&window.parent!==window)window.parent.postMessage({namespace:'543xvl-probe-1',kind,value},'*');}
  let result=null, marks={}, selected=null, side='F', view=[...full], storageOK=true;
  const fields=Object.keys(data.spec.defaults), bools=['socket','dual_bios','feature','eeprom','led'];
  const svgNode=(name,attrs={})=>{const el=document.createElementNS(ns,name);for(const[k,v]of Object.entries(attrs))el.setAttribute(k,v);return el;};
  const node=(name,text,cls)=>{const el=document.createElement(name);if(text!==undefined)el.textContent=text;if(cls)el.className=cls;return el;};
  function options(){return Object.fromEntries(fields.map(k=>[k,bools.includes(k)?$(k).checked:k==='boards'?Number($(k).value):$(k).value]));}
  function identity(){const c={...result.configuration};delete c.boards;return JSON.stringify([data.source_hashes,c,$('build').value.trim()||'Плата 1']);}
  function storageKey(){return '543xVL:assembly:v1:'+identity();}
  function message(s,error=false){$('status').textContent=s;$('status').classList.toggle('error',error);}
  function loadMarks(){marks={};try{const saved=JSON.parse(localStorage.getItem(storageKey())||'{}');marks=cleanMarks(saved);}catch(e){storageOK=false;}}
  function cleanMarks(m){if(!m||typeof m!=='object'||Array.isArray(m))throw Error('Неверный формат отметок.');const ids=new Set(data.parts.map(r=>r.id)), clean={};for(const[id,v]of Object.entries(m)){if(!ids.has(id)||!v||typeof v!=='object'||typeof v.bought!=='boolean'||typeof v.fitted!=='boolean')throw Error('Повреждённая запись: '+id);clean[id]={bought:v.bought,fitted:v.fitted};}return clean;}
  function persist(){try{localStorage.setItem(storageKey(),JSON.stringify(marks));localStorage.setItem('543xVL:last:007',JSON.stringify({options:result.configuration,build:$('build').value}));}catch(e){storageOK=false;message('Браузер не сохраняет отметки автоматически. Используйте «Сохранить отметки».');}}
  function update(){
    try{result=Assembly.generate(data.spec,data.parts,options());loadMarks();$('workspace').classList.remove('invalid');
      document.querySelectorAll('.exports button').forEach(b=>b.disabled=false);
      message('Комплектация: '+result.configuration.gpu+' · '+data.spec.dram_options[result.configuration.dram].mpn+(result.configuration.dram==='mosel'?' (предварительный кандидат)':' (штатная Samsung, замена не обязательна)')+' · '+result.configuration.rom.toUpperCase()+' · U7 '+result.configuration.u7.toUpperCase()+' · '+result.gerber+(storageOK?'':' · Автосохранение недоступно — сохраняйте JSON.'));
      persist();renderTable();renderBoard();showDetails();showNet();
    }catch(e){result=null;$('workspace').classList.add('invalid');message(e.message,true);document.querySelectorAll('.exports button').forEach(b=>b.disabled=b.id!=='load-progress');$('parts').replaceChildren();$('progress-text').textContent='Исправьте параметры комплектации';$('progress').value=0;}
  }
  function matchingRows(ref){return result.rows.filter(r=>r.ref===ref);}
  function select(ref){
    selected=ref;
    probe('ref',ref);
    const fp=data.footprints[ref];
    if(fp&&fp.side!==side&&!fp.pads.some(p=>p.through))side=fp.side;
    renderTable();renderBoard();showDetails();showNet();
    const row=[...$('parts').children].find(r=>r.dataset.ref===ref);if(row)row.scrollIntoView({block:'nearest',behavior:'smooth'});
  }
  function renderTable(){
    if(!result)return;
    const query=$('search').value.trim().toLowerCase(), omitted=$('show-dnp').checked;
    const frag=document.createDocumentFragment();
    const active=result.rows.filter(r=>r.qty), done=active.filter(r=>marks[r.id]?.fitted).length;
    $('progress-text').textContent=`Установлено ${done} из ${active.length} позиций BOM · ${$('build').value||'Плата 1'}`;
    $('progress').max=active.length||1;$('progress').value=done;
    for(const r of result.rows){
      if((!r.qty&&!omitted)||![r.id,r.ref,r.value,r.mpn,r.package,r.note].join(' ').toLowerCase().includes(query))continue;
      const tr=node('tr');tr.dataset.ref=r.ref||r.id;tr.dataset.id=r.id;tr.classList.toggle('active',(r.ref||r.id)===selected);tr.classList.toggle('omitted',!r.qty);
      const ref=node('td'), button=node('button',r.id);button.onclick=()=>select(r.ref||r.id);ref.append(button,node('small',r.value));tr.append(ref);
      const mpn=node('td',r.mpn,'mpn');mpn.append(node('small',r.package));mpn.title=r.note;tr.append(mpn,node('td',r.qty?String(r.total):'DNP'));
      for(const flag of ['bought','fitted']){const td=node('td'),check=node('input');check.type='checkbox';check.disabled=!r.qty;check.checked=!!r.qty&&!!marks[r.id]?.[flag];check.setAttribute('aria-label',r.id+(flag==='bought'?' куплено':' установлено'));check.onchange=()=>{marks[r.id]={bought:false,fitted:false,...marks[r.id],[flag]:check.checked};persist();renderTable();renderBoard();};td.append(check);tr.append(td);}
      frag.append(tr);
    }
    $('parts').replaceChildren(frag);
    if(!$('parts').children.length){const tr=node('tr'),td=node('td','Ничего не найдено','empty');td.colSpan=5;tr.append(td);$('parts').append(tr);}
  }
  function renderBoard(){
    if(!result)return;
    svg.replaceChildren();svg.setAttribute('viewBox',view.join(' '));
    $('front').setAttribute('aria-pressed',side==='F');$('back').setAttribute('aria-pressed',side==='B');
    const group=svgNode('g',side==='B'?{transform:`translate(${2*full[0]+full[2]} 0) scale(-1 1)`}:{});
    group.append(svgNode('image',{href:data.drawings[side],x:full[0],y:full[1],width:full[2],height:full[3]}));
    renderCopper(group);
    const activeRef=ref=>ref.startsWith('TP')||matchingRows(ref).some(r=>r.qty);
    const refs=Object.entries(data.footprints).sort(([a,fa],[b,fb])=>Number(activeRef(a))-Number(activeRef(b))||fb.box[2]*fb.box[3]-fa.box[2]*fa.box[3]);
    for(const[ref,fp]of refs){
      const tp=ref.startsWith('TP'), rows=matchingRows(ref), active=rows.filter(r=>r.qty);
      if(tp&&!$('testpoints').checked)continue;
      if(!tp&&!rows.length)continue;
      if(fp.side!==side&&!fp.pads.some(p=>p.through))continue;
      const [x,y,w,h]=fp.box,rect=svgNode('rect',{x,y,width:Math.max(w,.8),height:Math.max(h,.8),rx:.2,'data-ref':ref,tabindex:'0',role:'button','aria-label':ref});
      rect.setAttribute('class','footprint'+(selected===ref?' selected':'')+(active.length&&active.every(r=>marks[r.id]?.fitted)?' fitted':'')+(!active.length&&!tp?' dnp':''));
      const title=svgNode('title');title.textContent=ref+' · '+(active[0]?.mpn||fp.value);rect.append(title);
      rect.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();select(ref);}};group.append(rect);
      if($('pin-pick').checked)for(const pad of fp.pads){
        if(!pad.number||!pad.net)continue;
        const [px,py]=pad.at,[pw,ph]=pad.size;
        const hit=svgNode('rect',{x:px-pw/2,y:py-ph/2,width:pw,height:ph,transform:`rotate(${-pad.angle} ${px} ${py})`,class:'pad-hit','data-ref':ref,'data-pad':pad.number,'data-net':pad.net});
        const label=svgNode('title');label.textContent=ref+'.'+pad.number+' · '+pad.net;hit.append(label);group.append(hit);
      }
      const pad=fp.pads.find(p=>p.number==='1');
      if(pad&&(selected===ref||/^U\d/.test(ref)))group.append(svgNode('circle',{cx:pad.at[0],cy:pad.at[1],r:tp?.4:.3,class:'pin-one'}));
    }
    for(const endpoint of data.nets[selectedNet]||[]){
      if(endpoint.side!==side&&!endpoint.through)continue;
      group.append(svgNode('circle',{cx:endpoint.at[0],cy:endpoint.at[1],r:.55,class:'net-pad','data-net':selectedNet,'data-ref':endpoint.ref,'data-pad':endpoint.pad}));
    }
    svg.append(group);
  }
  function renderCopper(group){
    const mode=$('copper-layer').value, layers=mode==='view'?[side]:mode==='both'?['F','B']:[mode];
    const all=$('all-copper').checked;
    const visible=n=>all||(selectedNet&&n===selectedNet);
    const color=(n,s)=>n===selectedNet?'#007d99':s==='F'?'#bd6b43':'#5969bb';
    const target=svgNode('g',{'pointer-events':'none',class:'copper'});
    function arc(t){
      const [a,b,c]=[t.start,t.mid,t.end],d=2*(a[0]*(b[1]-c[1])+b[0]*(c[1]-a[1])+c[0]*(a[1]-b[1]));
      if(Math.abs(d)<1e-10)return `M ${a} L ${c}`;
      const q=v=>v[0]*v[0]+v[1]*v[1],x=(q(a)*(b[1]-c[1])+q(b)*(c[1]-a[1])+q(c)*(a[1]-b[1]))/d,
        y=(q(a)*(c[0]-b[0])+q(b)*(a[0]-c[0])+q(c)*(b[0]-a[0]))/d,r=Math.hypot(a[0]-x,a[1]-y),
        angle=v=>Math.atan2(v[1]-y,v[0]-x),norm=v=>(v+Math.PI*4)%(Math.PI*2),end=norm(angle(c)-angle(a)),mid=norm(angle(b)-angle(a)),sweep=mid<end;
      return `M ${a} A ${r} ${r} 0 ${Number((sweep?end:Math.PI*2-end)>Math.PI)} ${Number(sweep)} ${c}`;
    }
    if($('copper-zones').checked)for(const z of data.copper.zones){
      if(!layers.includes(z.side)||!visible(z.net))continue;
      target.append(svgNode('path',{d:z.rings.map(r=>'M '+r.map(p=>p.join(',')).join(' L ')+' Z').join(' '),
        fill:color(z.net,z.side),'fill-rule':'evenodd',opacity:z.net===selectedNet?.32:.12,class:'copper-zone','data-net':z.net,'data-side':z.side}));
    }
    for(const t of data.copper.tracks){
      if(!layers.includes(t.side)||!visible(t.net))continue;
      target.append(svgNode('path',{d:t.mid?arc(t):`M ${t.start} L ${t.end}`,fill:'none',stroke:color(t.net,t.side),
        'stroke-width':t.width,'stroke-linecap':'round',opacity:t.net===selectedNet?1:.45,class:'copper-track','data-net':t.net,'data-side':t.side}));
    }
    for(const v of data.copper.vias){
      if(!visible(v.net))continue;
      target.append(svgNode('circle',{cx:v.at[0],cy:v.at[1],r:(v.size+v.drill)/4,fill:'none',stroke:color(v.net,side),
        'stroke-width':(v.size-v.drill)/2,class:'copper-via','data-net':v.net}));
    }
    group.append(target);
  }
  function showDetails(){
    const panel=$('details');panel.replaceChildren();
    if(!result||!selected){panel.append(node('h2','Выберите деталь'),node('p','Нажмите на плату или обозначение в таблице. Жёлтая точка на микросхеме отмечает вывод 1.'));return;}
    const fp=data.footprints[selected],rows=result.rows.filter(r=>(r.ref||r.id)===selected);
    panel.append(node('h2',selected+(fp?' · '+(fp.side==='B'?'сторона пайки':'сторона компонентов'):'')));
    if(fp){const pins=node('div',undefined,'pin-buttons');
      for(const pad of fp.pads){if(!pad.number)continue;const button=node('button',pad.number+' · '+(pad.net||'не подключён'));button.dataset.pin=pad.number;button.disabled=!pad.net;button.onclick=()=>chooseNet(pad.net);pins.append(button);}panel.append(pins);
    }
    if(selected.startsWith('TP')&&fp){panel.append(node('p','Контрольная точка '+fp.value+'. Площадка 0,8 мм; отдельная деталь не покупается.'),node('p','Для тактовых сигналов используйте короткое заземление пробника. Измерительная точка не является разъёмом питания.','small'));return;}
    for(const r of rows){
      panel.append(node('p',`${r.qty?'Установить':'Не устанавливать'}: ${r.id} · ${r.mpn} · ${r.qty} шт. на плату`));
      if(r.note)panel.append(node('p',r.note,'small'));
      for(const doc of r.documents||[]){const a=node('a','PDF · '+doc.split('/').pop());a.href='https://github.com/adsdevdoo/543xVL/blob/main/datasheets/'+doc.split('/').map(encodeURIComponent).join('/');a.target='_blank';a.rel='noopener';const p=node('p');p.append(a);panel.append(p);}
    }
    if(!fp)panel.append(node('p','Покупная принадлежность; отдельного посадочного места на плате нет.','small'));
  }
  function chooseNet(name){
    if(!data.nets[name]){message('Цепь не найдена: '+name,true);return;}
    selectedNet=name;$('net-search').value=name;renderBoard();showNet();
    probe('net',name);
  }
  function showNet(){
    const panel=$('net-details');panel.replaceChildren();
    if(!selectedNet){panel.append(node('p','Нажмите на вывод или найдите цепь по имени. Подсветка показывает выводы, дорожки, переходные отверстия и заполненные зоны выбранной цепи. Это проектные данные, а не результат прозвонки.'));return;}
    const endpoints=data.nets[selectedNet]||[];
    panel.append(node('h3',selectedNet+' · '+endpoints.length+' площадок'),node('p','Все площадки цепи, включая DNP. Выберите слой меди; нижний вид зеркальный. Зоны показаны с сохранением вырезов.'));
    for(const ep of endpoints){const active=ep.ref.startsWith('TP')||matchingRows(ep.ref).some(r=>r.qty);const b=node('button',ep.ref+'.'+ep.pad+' · '+ep.side+(active?'':' · DNP'));b.dataset.endpoint=ep.ref+'.'+ep.pad;b.onclick=()=>{select(ep.ref);$('focus').click();};panel.append(b);}
  }
  for(const name of Object.keys(data.nets)){const option=node('option');option.value=name;$('net-names').append(option);}
  $('net-find').onclick=()=>{const query=$('net-search').value.trim();chooseNet(Object.keys(data.nets).find(n=>n.toLowerCase()===query.toLowerCase())||query);};
  $('net-search').onkeydown=e=>{if(e.key==='Enter')$('net-find').click();};
  $('net-clear').onclick=()=>{selectedNet='';$('net-search').value='';renderBoard();showNet();};
  $('pin-pick').onchange=renderBoard;
  for(const id of ['copper-layer','all-copper','copper-zones'])$(id).onchange=renderBoard;
  function setView(next){view=next;svg.setAttribute('viewBox',view.join(' '));}
  function zoom(factor,point){const [x,y,w,h]=view, p=point||[x+w/2,y+h/2];if(w*factor<full[2]/25||w*factor>full[2]*2)return;setView([p[0]-(p[0]-x)*factor,p[1]-(p[1]-y)*factor,w*factor,h*factor]);}
  function screenPoint(e){const pt=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());return[pt.x,pt.y];}
  svg.onwheel=e=>{e.preventDefault();zoom(e.deltaY<0?.82:1.22,screenPoint(e));};
  let drag=null;
  svg.onpointerdown=e=>{if(e.button!==0)return;drag={point:screenPoint(e),client:[e.clientX,e.clientY],view:[...view],ref:e.target.closest('[data-ref]')?.dataset.ref,net:e.target.dataset.net};svg.setPointerCapture(e.pointerId);};
  svg.onpointermove=e=>{if(!drag)return;const p=screenPoint(e);setView([view[0]+drag.point[0]-p[0],view[1]+drag.point[1]-p[1],view[2],view[3]]);};
  svg.onpointerup=e=>{if(!drag)return;const old=drag;drag=null;if(svg.hasPointerCapture(e.pointerId))svg.releasePointerCapture(e.pointerId);if(old.ref&&Math.hypot(e.clientX-old.client[0],e.clientY-old.client[1])<5){select(old.ref);if(old.net)chooseNet(old.net);}};svg.onpointercancel=()=>{drag=null;};
  $('front').onclick=()=>{side='F';renderBoard();};$('back').onclick=()=>{side='B';renderBoard();};$('fit').onclick=()=>setView([...full]);
  $('zoom-in').onclick=()=>zoom(.7);$('zoom-out').onclick=()=>zoom(1.4);
  $('focus').onclick=()=>{const f=data.footprints[selected];if(!f)return;const[x,y,w,h]=f.box;const width=Math.max(w+12,28),height=Math.max(h+12,22);const centre=side==='B'?2*full[0]+full[2]-(x+w/2):x+w/2;setView([centre-width/2,y+h/2-height/2,width,height]);};
  function download(name,body,type){const url=URL.createObjectURL(new Blob([body],{type})),a=node('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);}
  $('purchase').onclick=()=>result&&download('543xVL-007-purchase.csv','\ufeff'+Assembly.csv(result,true),'text/csv;charset=utf-8');
  $('population').onclick=()=>result&&download('543xVL-007-population.csv','\ufeff'+Assembly.csv(result),'text/csv;charset=utf-8');
  $('config-export').onclick=()=>result&&download('543xVL-007-configuration.json',JSON.stringify({...result,source_hashes:data.source_hashes},null,2),'application/json');
  $('save-progress').onclick=()=>result&&download('543xVL-007-progress.json',JSON.stringify({format:'543xVL-progress-1',source_hashes:data.source_hashes,configuration:result.configuration,build:$('build').value,marks},null,2),'application/json');
  $('load-progress').onclick=()=>$('import-file').click();
  $('import-file').onchange=async e=>{const file=e.target.files[0];if(!file)return;try{if(file.size>2000000)throw Error('Слишком большой файл.');const saved=JSON.parse(await file.text());if(saved.format!=='543xVL-progress-1'||JSON.stringify(saved.source_hashes)!==JSON.stringify(data.source_hashes))throw Error('Файл относится к другой версии карты или платы.');const c=Assembly.normalize(data.spec,saved.configuration),next=cleanMarks(saved.marks);if(typeof saved.build!=='string'||saved.build.length>80)throw Error('Неверное имя экземпляра.');setControls(c);$('build').value=saved.build;update();marks=next;persist();renderTable();renderBoard();message('Отметки восстановлены для '+saved.build);}catch(err){message(err.message,true);}finally{e.target.value='';}};
  function setControls(c){for(const key of fields)if(bools.includes(key))$(key).checked=c[key];else $(key).value=c[key];syncControls();}
  function syncControls(){const rom=$('rom').value;$('bank_select').disabled=rom!=='flash'||!$('dual_bios').checked;$('dual_bios').disabled=rom!=='flash';if(rom!=='flash')$('dual_bios').checked=false;$('socket').disabled=rom==='plcc'||rom==='flash';if(rom==='plcc')$('socket').checked=false;if(rom==='flash')$('socket').checked=true;}
  for(const key of fields)$(key).addEventListener('change',()=>{if(key==='gpu')$('gpu_mpn').value=$('gpu').value==='5434'?'CL-GD5434-QC-F':'';syncControls();update();});
  $('gpu_mpn').addEventListener('input',update);$('build').addEventListener('change',update);
  $('search').oninput=renderTable;$('show-dnp').onchange=renderTable;$('testpoints').onchange=renderBoard;
  try{const saved=JSON.parse(localStorage.getItem('543xVL:last:007')||'null');if(saved){setControls(Assembly.normalize(data.spec,saved.options));if(typeof saved.build==='string')$('build').value=saved.build.slice(0,80);}}catch(e){/* A changed or blocked storage profile starts with the explicit defaults. */}
  if(data.bundle_configuration)setControls(Assembly.normalize(data.spec,data.bundle_configuration));
  syncControls();update();
  window.addEventListener('message',event=>{
    const m=event.data;
    if(event.source!==window.parent||window.parent===window||m?.namespace!=='543xvl-probe-1'||typeof m.value!=='string')return;
    probing=true;
    try{
      if(m.kind==='ref'&&data.footprints[m.value]){select(m.value);$('focus').click();}
      if(m.kind==='net'&&data.nets[m.value])chooseNet(m.value);
    }finally{probing=false;}
  });
  probe('ready','');
})();
