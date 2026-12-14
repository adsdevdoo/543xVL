/* Shared offline browser/Node population engine. Rules live in variants.json. */
(function (root) {
  'use strict';
  function normalize(spec, options) {
    for (const key of Object.keys(options)) if (!(key in spec.defaults)) throw Error('Неизвестная настройка: '+key);
    const c={...spec.defaults,...options};
    for (const [key,values] of Object.entries(spec.choices)) if (!values.includes(c[key])) throw Error('Неверный вариант: '+key);
    for (const key of ['socket','dual_bios','feature','eeprom','led']) if (typeof c[key]!=='boolean') throw Error('Неверный тип: '+key);
    if (!Number.isInteger(c.boards)||c.boards<1||c.boards>1000) throw Error('Количество плат: целое число от 1 до 1000.');
    if (c.dual_bios&&c.rom!=='flash') throw Error('Два банка доступны только для Flash DIP.');
    if (c.rom==='flash'&&!c.socket) throw Error('Flash требует панельку DIP для программирования вне платы.');
    if (c.rom==='plcc') c.socket=false;
    c.gpu_mpn=String(c.gpu_mpn).trim().toUpperCase();
    if (!c.gpu_mpn&&c.gpu==='5434') c.gpu_mpn='CL-GD5434-QC-F';
    if (!new RegExp('^CL-GD'+c.gpu+'-QC-[A-Z0-9]+$').test(c.gpu_mpn)) throw Error('Укажите полную маркировку донора CL-GD'+c.gpu+'-QC-…; суффикс ревизии нельзя угадывать.');
    return c;
  }
  function generate(spec, parts, options) {
    const c=normalize(spec,options), rows=parts.map(r=>({...r})), byid=Object.fromEntries(rows.map(r=>[r.id,r]));
    for (const rule of spec.rules) if (Object.entries(rule.when).every(([k,v])=>Array.isArray(v)?v.includes(c[k]):c[k]===v))
      for (const [id,patch] of Object.entries(rule.set)) Object.assign(byid[id],patch);
    Object.assign(byid.U1,{value:'Cirrus Logic GD'+c.gpu,mpn:c.gpu_mpn,note:'208-pin QC donor/NOS; verify the full marking and condition. Selection does not establish bench compatibility.'});
    for (const ref of ['U2','U3','U4','U5']) Object.assign(byid[ref],spec.dram_options[c.dram]);
    for (const r of rows) r.total=r.qty*c.boards;
    return {revision:spec.revision,configuration:c,rows,gerber:'543xVL-006-U7-'+c.u7.toUpperCase()+'.zip',
      notice:'Prototype, not hardware-qualified. Shunts: five general strap spares, plus one for a JP4 bank-selector population; fit according to the assembly instructions. Flash programming is off-board; no DOS flashing or automatic PCI/VLB BIOS selection.'};
  }
  function purchaseRows(result) {
    const groups=new Map();
    for (const r of result.rows) {
      if (!r.qty) continue;
      const key=JSON.stringify([r.mpn,r.package]);
      if (!groups.has(key)) groups.set(key,{mpn:r.mpn,package:r.package,qty:0,total:0,ids:[],notes:[]});
      const g=groups.get(key);g.qty+=r.qty;g.total+=r.total;g.ids.push(r.id);
      if (r.note&&!g.notes.includes(r.note)) g.notes.push(r.note);
    }
    return [...groups.values()];
  }
  function csv(result,grouped=false) {
    const rows=grouped ? [['Manufacturer part number','Package','Qty per board','Total qty','Reference(s)','Notes'],
      ...purchaseRows(result).map(r=>[r.mpn,r.package,r.qty,r.total,r.ids.join(' '),r.notes.join(' | ')])] :
      [['Reference','PCB reference','Qty per board','Total qty','Value','Package','Manufacturer part number','Assembly note'],
      ...result.rows.map(r=>[r.id,r.ref||'',r.qty,r.total,r.value,r.package,r.mpn,r.note])];
    return rows.map(row=>row.map(v=>String(v).includes('"')||/[\n\r,]/.test(String(v))?'"'+String(v).replace(/"/g,'""')+'"':String(v)).join(',')).join('\n')+'\n';
  }
  const api={normalize,generate,purchaseRows,csv};
  if (typeof module!=='undefined') module.exports=api; else root.Assembly=api;
})(globalThis);
