(function(root){
 'use strict';
 function select(result,data){
  const rows=[],manual=[],excluded=[],seen=new Set(),socket=result.rows.some(r=>r.id==='U8_socket'&&r.qty);
  for(const r of result.rows){
   if(!r.qty)continue;
   if(socket&&['U8_EPROM','U8_FLASH'].includes(r.id)){manual.push(r.id);continue;}
   if(!r.ref||!data.rows[r.ref]){excluded.push(r.id);continue;}
   if(seen.has(r.ref))throw Error('Повторная установка '+r.ref);seen.add(r.ref);
   rows.push({ref:r.ref,id:r.id,mpn:r.mpn,package:r.package,...data.rows[r.ref]});
  }
  rows.sort((a,b)=>a.ref<b.ref?-1:a.ref>b.ref?1:0);
  return {format:'543xvl-population-placement-1',configuration:result.configuration,convention:data.convention,status:data.status,origin_board_mm:data.origin_board_mm,rows,manual_insert:manual,non_placement_items:excluded,source_sha256:data.source_sha256};
 }
 function csv(rows,smd=false){
  const q=v=>/[",\n\r]/.test(String(v))?'"'+String(v).replace(/"/g,'""')+'"':String(v);
  return [['Designator','Mid X','Mid Y','Layer','Rotation','MPN','Mount','BOM ID'],...rows.filter(r=>!smd||r.mount==='SMD').map(r=>[r.ref,r.x_mm.toFixed(6)+'mm',r.y_mm.toFixed(6)+'mm',r.side,r.rotation_deg.toFixed(6),r.mpn,r.mount,r.id])].map(r=>r.map(q).join(',')).join('\n')+'\n';
 }
 root.Placement={select,csv};if(typeof module!=='undefined')module.exports=root.Placement;
})(globalThis);
