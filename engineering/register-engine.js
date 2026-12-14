/* Documented readback decoder. No port access and no register-writing interface. */
(function(root){
 'use strict';
 const required=['SR0F','SR16','SR1E','SR1F','CR11','CR27'];
 function parse(text){
  if(typeof text!=='string'||text.length>1048576)throw Error('Файл слишком большой');
  const regs={};let start=0,end=0,summary=0;
  for(const raw of text.split(/\r?\n/)){
   const row=raw.trim().split(',');
   if(row[0]==='REGDUMP'){if(row.join(',')!=='REGDUMP,1'||++start!==1)throw Error('Некорректный REGDUMP');}
   if(row[0]==='REG'){
    if(start!==1||end||row.length!==4||!['SR','CR','GR'].includes(row[1])||!row.slice(2).every(x=>/^[0-9A-F]{2}$/.test(x)))throw Error('Некорректная запись REG');
    const key=row[1]+row[2];if(![...required,'GR18'].includes(key)||key in regs)throw Error('Неожиданный или повторный регистр');regs[key]=parseInt(row[3],16);
   }
   if(row[0]==='REGEND'){if(!start||row.join(',')!=='REGEND,RESTORED'||++end!==1)throw Error('Некорректный конец снимка');}
   if(row[0]==='SUMMARY'){if(!end||row.length!==5||!row.slice(1).every(x=>/^\d+$/.test(x))||row[4]!=='0'||++summary!==1)throw Error('Снимок завершился с ошибкой');}
   if(row[0]==='REGSKIP')throw Error('Чип не поддерживается; регистры не сняты');
  }
  if(start!==1||end!==1||summary!==1||required.some(k=>!(k in regs)))throw Error('Неполный снимок REGS');
  const id=regs.CR27&252;if(![160,168].includes(id))throw Error('Неподдерживаемый CR27');
  if(id===160&&!('GR18' in regs))throw Error('Нет GR18 для семейства GD5430');
  if(id===168&&'GR18' in regs)throw Error('GR18 не определён для GD5434');
  return regs;
 }
 function decode(regs,model='auto',hfreq=null){
  if(required.some(k=>!Number.isInteger(regs[k])||regs[k]<0||regs[k]>255))throw Error('Некорректные байты регистров');
  const id=regs.CR27&252;
  if(![160,168].includes(id))throw Error('Неподдерживаемый CR27');
  const gpu=model==='auto'?(id===168?'5434':'5430-family'):model;
  if(!['5430','5430-family','5434','5440'].includes(gpu)||(id===168)!==(gpu==='5434'))throw Error('Маркировка противоречит CR27');
  if(hfreq!==null&&(!Number.isFinite(hfreq)||hfreq<1||hfreq>200))throw Error('Частота строк: 1–200 кГц или пустое поле');
  const n=regs.SR1F&63,mhz=n>=4?n*14.31818/8:null,m=mhz===null?null:1000/mhz;
  const ext=!(regs.SR0F&4),width=[null,16,32,64][(regs.SR0F>>3)&3],cycles=regs.CR11&64?5:3;
  const timing=m===null?[]:[
   ['tRP',ext?3*m-1.5:2.5*m-2,40,'RAS precharge minimum'],
   ['tRAS',ext?4*m-1:3.5*m,60,'RAS active minimum'],
   ['tRC',(ext?7:6)*m,110,'Random cycle; reference only'],
   ['tRAC',ext?4.5*m-1:4*m-1,60,'RAS access budget'],
   ['tCAC',m+3,15,'CAS access budget'],
   ['tRCD',ext?3*m:2.5*m-7.5,20,'RAS to CAS minimum; not an upper-bound qualification']
  ].map(([name,available_ns,required_ns,meaning])=>({name,available_ns,required_ns,margin_ns:available_ns-required_ns,meaning,status:available_ns>=required_ns?'NUMERIC_BOUND_ONLY':'BELOW_PUBLISHED_LIMIT'}));
  return {format:'543xvl-register-decode-1',physical_hardware_tested:false,gpu,registers:regs,
   reference_mhz:14.31818,mclk_mhz:mhz,mclk_period_ns:m,mclk_code:n,
   memory_interface_bits:width,effective_bandwidth_bits:gpu==='5434'?width:(width===64?32:width),
   ras_timing:ext?'extended':'standard',refresh_cycles_per_scanline:cycles,
   maximum_scanline_us_for_512_cycles_8ms:8000/Math.ceil(512/cycles),
   entered_horizontal_khz:hfreq,refresh_512_cycles_ms:hfreq===null?null:Math.ceil(512/cycles)/hfreq,
   refresh_check:hfreq===null?'NEEDS_SCANLINE_FREQUENCY':Math.ceil(512/cycles)/hfreq<=8?'NUMERIC_BOUND_ONLY':'TOO_SLOW',
   fast_page_writes:!(regs.SR0F&64),fifo_threshold_code:regs.SR16&15,
   vlb_delay:gpu==='5430-family'?null:gpu==='5440'?{non_blt_cycles:4+((regs.SR16>>6)&1)*2+((regs.SR16>>4)&1)}:
    {io_write:(regs.SR16>>6)&1,io_read:1+((regs.SR16>>6)&1),memory_write:(regs.SR16>>4)&1,memory_read:1+((regs.SR16>>4)&1)},
   vclk_source:regs.SR1F&64?(regs.SR1E&1?'MCLK / 2':'MCLK'):'VCLK synthesizer',timing,
   status:'CALCULATED_SETTINGS_NOT_HARDWARE_QUALIFICATION',
   notes:['Samsung KM416C256BJ-6 подходит; замена не обязательна.',
    'MCLK рассчитана из кода и номинальных 14.31818 МГц; частота не измерена. Максимум конкретной ревизии GPU проверяется отдельно.',
    'GD5440 нельзя отличить от семейства GD5430 только по этому CR27: нужна маркировка корпуса.',
    'Таблица сравнивает часть паспортных временных границ. Нагрузка, перекосы, все режимы чтения/записи и реальные фронты не квалифицированы.',
    'tRCD max в Samsung задаёт условия применимости tRAC; не является самостоятельным запретом длинного интервала RAS–CAS.',
    'Горизонтальная частота вводится отдельно; не выводится из имени видеорежима.']};
 }
 const api={parse,decode};root.CirrusRegisters=api;if(typeof module!=='undefined')module.exports=api;
})(globalThis);
