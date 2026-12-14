'use strict';
const byId=id=>document.getElementById(id);let decoded=null;
function show(){try{
 const raw=byId('hfreq').value;decoded=CirrusRegisters.decode(CirrusRegisters.parse(byId('dump').value),byId('gpu-model').value,raw===''?null:Number(raw));
 byId('reg-status').textContent='Снимок разобран. '+decoded.status;
 const summary=document.createElement('p');summary.textContent='GD'+decoded.gpu+' · MCLK '+(decoded.mclk_mhz===null?'не определена':decoded.mclk_mhz.toFixed(3)+' МГц')+' · интерфейс '+decoded.memory_interface_bits+' бит · RAS '+decoded.ras_timing+' · регенерация '+decoded.refresh_cycles_per_scanline+' циклов/строку';
 const table=document.createElement('table');const head=document.createElement('tr');for(const s of ['Параметр','Интервал GPU, нс','Граница Samsung, нс','Разность, нс']){const c=document.createElement('th');c.textContent=s;head.append(c);}table.append(head);
 for(const row of decoded.timing){const tr=document.createElement('tr');for(const s of [row.name,row.available_ns.toFixed(2),row.required_ns.toFixed(2),row.margin_ns.toFixed(2)]){const td=document.createElement('td');td.textContent=s;tr.append(td);}table.append(tr);}byId('reg-readable').replaceChildren(summary,table);
 byId('reg-output').textContent=JSON.stringify(decoded,null,2);byId('reg-export').disabled=false;
}catch(e){decoded=null;byId('reg-status').textContent=e.message;byId('reg-output').textContent='';byId('reg-readable').replaceChildren();byId('reg-export').disabled=true;}}
byId('reg-file').onchange=async e=>{try{const f=e.target.files[0];if(!f)return;if(f.size>1048576)throw Error('Файл слишком большой');byId('dump').value=await f.text();show();}catch(e){decoded=null;byId('reg-export').disabled=true;byId('reg-readable').replaceChildren();byId('reg-output').textContent='';byId('reg-status').textContent=e.message;}};
byId('decode').onclick=show;byId('gpu-model').onchange=show;byId('hfreq').onchange=show;
byId('reg-export').onclick=()=>{if(!decoded)return;const u=URL.createObjectURL(new Blob([JSON.stringify(decoded,null,2)+'\n'],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download='cirrus-registers.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);};
