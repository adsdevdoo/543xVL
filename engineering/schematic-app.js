(function(){
  'use strict';
  const data=JSON.parse(document.getElementById('data').textContent),$=id=>document.getElementById(id),svg=$('schematic'),ns='http://www.w3.org/2000/svg';
  const full=svg.getAttribute('viewBox').split(/\s+/).map(Number);let view=[...full],ref='',net='',drag=null,pending=[];
  const el=(name,attrs={})=>{const x=document.createElementNS(ns,name);for(const[k,v]of Object.entries(attrs))x.setAttribute(k,v);return x;};
  const overlay=el('g');svg.append(overlay);
  function send(kind,value){const m={namespace:'543xvl-probe-1',kind,value};if($('pcb').dataset.ready)$('pcb').contentWindow.postMessage(m,'*');else pending.push(m);}
  function box(){svg.setAttribute('viewBox',view.join(' '));}
  function focusRef(){const ss=data.symbols.filter(s=>s.ref===ref);if(!ss.length)return;const x=Math.min(...ss.map(s=>s.box[0])),y=Math.min(...ss.map(s=>s.box[1])),r=Math.max(...ss.map(s=>s.box[0]+s.box[2])),b=Math.max(...ss.map(s=>s.box[1]+s.box[3]));view=[x-5,y-5,Math.max(35,r-x+10),Math.max(28,b-y+10)];box();}
  function chooseRef(value,forward=true){if(!data.symbols.some(s=>s.ref===value))return;ref=value;$('reference').value=value;draw();focusRef();if(forward)send('ref',value);}
  function chooseNet(value,forward=true){if(!data.nets[value])return;net=value;$('net').value=value;draw();if(forward)send('net',value);}
  function draw(){
    overlay.replaceChildren();
    for(const s of data.symbols){const[x,y,w,h]=s.box,r=el('rect',{x,y,width:w,height:h,class:'hit'+(s.ref===ref?' active':''),'data-ref':s.ref,tabindex:0,role:'button','aria-label':s.ref+' '+s.value});r.onkeydown=e=>{if(e.key==='Enter')chooseRef(s.ref);};overlay.append(r);
      for(const p of s.pins){const c=el('circle',{cx:p.at[0],cy:p.at[1],r:1,class:'pin-hit','data-ref':s.ref,'data-net':p.net,'data-pin':p.number});const t=el('title');t.textContent=s.ref+'.'+p.number+' '+p.name+' '+p.net;c.append(t);overlay.append(c);}}
    if(net){for(const w of data.wires)if(w.net===net)overlay.append(el('polyline',{points:w.points.map(p=>p.join(',')).join(' '),class:'wire-mark'}));for(const s of data.symbols)for(const p of s.pins)if(p.net===net)overlay.append(el('circle',{cx:p.at[0],cy:p.at[1],r:.65,class:'net-mark'}));}
    $('selection').textContent=(ref?ref+' · '+data.symbols.find(s=>s.ref===ref).value:'Выберите компонент')+(net?' · '+net:'');
    $('endpoints').replaceChildren();for(const p of data.nets[net]||[]){const b=document.createElement('button');b.textContent=p.ref+'.'+p.pin+' '+p.function;b.dataset.endpoint=p.ref+'.'+p.pin;b.onclick=()=>chooseRef(p.ref);$('endpoints').append(b);}
  }
  const point=e=>{const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());return[p.x,p.y];};
  svg.onwheel=e=>{e.preventDefault();const p=point(e),f=e.deltaY<0?.8:1.25;if(view[2]*f<8||view[2]*f>full[2]*2)return;view=[p[0]-(p[0]-view[0])*f,p[1]-(p[1]-view[1])*f,view[2]*f,view[3]*f];box();};
  svg.onpointerdown=e=>{if(e.button!==0)return;drag={point:point(e),x:e.clientX,y:e.clientY,ref:e.target.dataset.ref,net:e.target.dataset.net};svg.setPointerCapture(e.pointerId);};
  svg.onpointermove=e=>{if(!drag)return;const p=point(e);view[0]+=drag.point[0]-p[0];view[1]+=drag.point[1]-p[1];box();};
  svg.onpointerup=e=>{if(!drag)return;const d=drag;drag=null;svg.releasePointerCapture(e.pointerId);if(Math.hypot(e.clientX-d.x,e.clientY-d.y)<5){if(d.ref)chooseRef(d.ref);if(d.net)chooseNet(d.net);}};svg.onpointercancel=()=>{drag=null;};
  $('find-ref').onclick=()=>{const q=$('reference').value.trim().toUpperCase();if(data.symbols.some(s=>s.ref===q))chooseRef(q);else $('selection').textContent='Компонент не найден';};
  $('find-net').onclick=()=>{const q=$('net').value.trim().replace(/^\//,''),name=Object.keys(data.nets).find(n=>n.replace(/^\//,'').toLowerCase()===q.toLowerCase());if(name)chooseNet(name);else $('selection').textContent='Цепь не найдена';};
  $('fit').onclick=()=>{view=[...full];box();};$('clear').onclick=()=>{net='';$('net').value='';draw();};
  for(const [id,names]of [['refs',[...new Set(data.symbols.map(s=>s.ref))]],['nets',Object.keys(data.nets)]])for(const n of names){const o=document.createElement('option');o.value=n;$(id).append(o);}
  window.addEventListener('message',e=>{if(e.source!==$('pcb').contentWindow||e.data?.namespace!=='543xvl-probe-1')return;const m=e.data;if(m.kind==='ready'){$('pcb').dataset.ready='1';for(const q of pending)$('pcb').contentWindow.postMessage(q,'*');pending=[];}if(m.kind==='ref')chooseRef(m.value,false);if(m.kind==='net')chooseNet(m.value,false);});
  $('pcb').srcdoc=new TextDecoder().decode(Uint8Array.from(atob($('board-html').textContent),c=>c.charCodeAt(0)));
  const query=new URLSearchParams(location.hash.slice(1));if(query.has('ref'))chooseRef(query.get('ref'));if(query.has('net'))chooseNet(query.get('net'));draw();
})();
