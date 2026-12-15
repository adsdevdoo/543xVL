/* Bounded offline parser; logs are data and are never inserted as HTML. */
(function(root){
 'use strict';
 const biosNames=['TEXT_MODE','CURSOR_SHAPE','CURSOR_PAGES','CHARACTER_ATTRIBUTE','SCROLL_UP_GUARDS','SCROLL_DOWN_GUARDS','SCROLL_CLEAR_GUARDS','TELETYPE','WRITE_STRING','DAC_SINGLE','DAC_BLOCK','FONT_8X16_PLANE2','PACKED_PIXEL','PLANAR_PIXEL_XOR'];
 const tests=['TEST','VBE','WALK','RANDOM','MARCH','MODETEST','BLT','BLTEXT','BIOS'],statuses=['PASS','FAIL','SKIP','ERROR','ABORT'];
 function number(s,hex=false,max=4294967295){if(!(hex?/^[0-9a-f]+$/i:/^\d+$/).test(s))throw Error('Некорректное число');const n=parseInt(s,hex?16:10);if(!Number.isSafeInteger(n)||n>max)throw Error('Число вне диапазона');return n;}
 function parse(text){
  if(typeof text!=='string'||text.length>1048576)throw Error('Журнал: максимум 1 MiB');
  const r={results:[],modes:[],bits:[],banks:[],samples:[],registers:null,summary:null,blt_cases:[],blt_restore:null,blt_suite:'BASIC',blt_seed:null,bios_cases:[],bios_restore:null};
  for(const line of text.split(/\r?\n/)){
   const a=line.trim().split(','),tag=a[0];
   if(tag==='RESULT'){
    if(a.length!==10||!tests.includes(a[1])||!statuses.includes(a[9]))throw Error('Некорректный RESULT');
    r.results.push({test:a[1],cycle:number(a[2]),mode:number(a[3],true,65535),bank:number(a[4],true,65535),offset:number(a[5],true,65535),expected:number(a[6],true,65535),actual:number(a[7],true,65535),errors:number(a[8]),status:a[9]});
   }else if(tag==='MODE'){
    if(a.length!==7||!['AVAILABLE','UNSUPPORTED','QUERY_FAILED'].includes(a[6]))throw Error('Некорректный MODE');
    r.modes.push({mode:number(a[1],true,65535),width:number(a[2],false,65535),height:number(a[3],false,65535),bpp:number(a[4],false,255),attributes:number(a[5],true,65535),status:a[6]});
   }else if(['BIT','BANK','ERROR'].includes(tag)){
    if(a.length!==(tag==='ERROR'?6:4)||!tests.slice(0,5).includes(a[1]))throw Error('Некорректный '+tag);
    if(tag==='ERROR')r.samples.push({test:a[1],bank:number(a[2],true,63),offset:number(a[3],true,65535),expected:number(a[4],true,65535),actual:number(a[5],true,65535)});
    else r[tag==='BIT'?'bits':'banks'].push({test:a[1],index:number(a[2],tag==='BANK',tag==='BIT'?15:63),errors:number(a[3])});
   }else if(tag==='SUMMARY'){
    if(a.length!==5||r.summary)throw Error('Нужен один SUMMARY на файл');
    r.summary={iterations:number(a[1]),errors:number(a[2]),ticks:number(a[3]),exit_code:number(a[4],false,5)};
   }else if(tag==='BIOSCASE'){
    if(a.length!==3||number(a[1],false,14)!==r.bios_cases.length+1||a[2]!==biosNames[r.bios_cases.length])throw Error('Некорректный BIOSCASE');r.bios_cases.push(a[2]);
   }else if(tag==='BIOSRESTORE'){
    if(a.length!==2||!['PASS','FAIL'].includes(a[1])||r.bios_restore)throw Error('Некорректный BIOSRESTORE');r.bios_restore=a[1];
   }else if(tag==='BLTSUITE'){
    if(a.join(',')!=='BLTSUITE,EXTENDED,64,1412534279'||r.blt_suite!=='BASIC'||r.blt_cases.length)throw Error('Некорректный BLTSUITE');r.blt_suite='EXTENDED';r.blt_seed=1412534279;
   }else if(tag==='BLTCASE'){
    if(a.length!==2||number(a[1],false,r.blt_suite==='EXTENDED'?64:10)!==r.blt_cases.length+1)throw Error('Некорректный BLTCASE');r.blt_cases.push(Number(a[1]));
   }else if(tag==='BLTRESTORE'){
    if(a.length!==2||!['PASS','FAIL'].includes(a[1])||r.blt_restore)throw Error('Некорректный BLTRESTORE');r.blt_restore=a[1];
   }
  }
  if(!r.summary)throw Error('Нет SUMMARY: журнал неполный');
  if(/(^|\n)REGDUMP,/.test(text)){r.registers=CirrusRegisters.parse(text);r.decoded=CirrusRegisters.decode(r.registers);}
  const kinds=[...new Set(r.results.map(x=>x.test))];
  r.kind=r.registers?'REGS':r.modes.length?'MODES':kinds.length?kinds.join('+'):'INFO_OR_SKIP';
  r.identity={cr27:(text.match(/CR27=0x([0-9A-F]{2})/)||[])[1]||null,vram_kib:(text.match(/(\d+) KiB/)||[])[1]||null};
  const count=r.blt_suite==='EXTENDED'?64:10,kind=r.blt_suite==='EXTENDED'?'BLTEXT':'BLT';
  if((r.blt_cases.length||r.blt_restore||kinds.some(k=>['BLT','BLTEXT'].includes(k)))&&r.summary.exit_code===0&&(r.blt_cases.length!==count||r.blt_restore!=='PASS'||r.results.length!==count||r.summary.iterations!==count||r.results.some(x=>x.status!=='PASS'||x.test!==kind)))throw Error('Неполный успешный BLT');
  if((r.bios_cases.length||r.bios_restore||kinds.includes('BIOS'))&&r.summary.exit_code===0&&(r.bios_cases.length!==14||r.bios_restore!=='PASS'||r.results.length!==14||r.summary.iterations!==14||r.results.some(x=>x.test!=='BIOS'||x.status!=='PASS')))throw Error('Неполный успешный BIOS');
  return r;
 }
 function differences(a,b,path='',out=[]){
  if(JSON.stringify(a)===JSON.stringify(b))return out;
  if(a&&b&&typeof a==='object'&&typeof b==='object'&&!Array.isArray(a)&&!Array.isArray(b)){
   for(const k of [...new Set([...Object.keys(a),...Object.keys(b)])].sort())differences(a[k],b[k],path?path+'.'+k:k,out);
  }else out.push({field:path,before:a===undefined?null:a,after:b===undefined?null:b});
  return out;
 }
 function compare(a,b){
  const compatible=a.kind===b.kind;
  const changes=differences(a,b).map(c=>({...c,explanation:c.field.startsWith('decoded.mclk')?'Расчёт по коду регистра и номинальному кварцу; это не измерение частоты.':c.field.startsWith('registers.')?'Изменились биты регистра: XOR=0x'+((c.before||0)^(c.after||0)).toString(16).padStart(2,'0'):c.field==='summary.ticks'?'Время по BIOS ticks; не показатель быстродействия без одинаковых условий.':c.field.startsWith('results')?'Сравните режим, цикл, адрес и ожидаемое/прочитанное слово.':c.field==='modes'?'Изменился список доступных режимов или их атрибуты.':'Различие зафиксировано; причина не определяется автоматически.'}));
  return {format:'543xvl-session-comparison-1',comparable_test_sequence:compatible,changes,
   limitation:compatible?'Одинаковые виды записей не доказывают одинаковую плату, BIOS, настройки или условия.':'Разные наборы тестов: результаты нельзя считать регрессией одного теста.',physical_hardware_tested:false};
 }
 function faultCandidates(log,signals,md=null){
  const observed=[...new Set([...log.bits.map(x=>x.index),...log.samples.flatMap(x=>Array.from({length:16},(_,b)=>b).filter(b=>((x.expected^x.actual)>>b)&1)),...log.results.filter(r=>r.errors&&!['MODETEST','BIOS'].includes(r.test)).flatMap(x=>Array.from({length:16},(_,b)=>b).filter(b=>((x.expected^x.actual)>>b)&1))])].sort((a,b)=>a-b);
  if(md!==null&&(!Number.isInteger(md)||md<0||md>63))throw Error('Линия MD: 0–63');
  // A CPU word bit is not a physical MD lane without a verified address/lane
  // mapping for this register configuration. Do not invent that mapping.
  return {observed_word_bits:observed,localization:md===null?'AMBIGUOUS_CPU_WORD_TO_MD':'EXPLICIT_MD_LINE',
   lines:signals.filter(s=>md===null?(log.summary.errors>0&&/^MD\d+$/.test(s.signal)):s.signal==='MD'+md),
   shared_controls:signals.filter(s=>!/^(MD\d+)$/.test(s.signal)),
   explanation:md===null&&log.summary.errors===0?'В журнале нет несовпадающих слов. Оснований выбирать неисправную микросхему нет.':md===null?'Без подтверждённой раскладки CPU→MD остаются все 64 линии данных. Адресные и управляющие линии, пайка, питание и GPU тоже могут давать ошибки. Это кандидаты для проверки, не диагноз микросхемы.':'Выбрана физическая MD-линия по отдельному измерению/наблюдению. Связанные выводы взяты из схемы; причина ошибки не установлена.'};
 }
 root.Diagnostic={parse,compare,faultCandidates};if(typeof module!=='undefined')module.exports=root.Diagnostic;
})(globalThis);
