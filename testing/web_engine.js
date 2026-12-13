(function(root){
  'use strict';
  function parse(text){
    const r={format:'diag543x-report-1',results:[],modes:[],summary:null,bank_errors:[],bit_errors:[],error_samples:[],hardware_identity:'Not recorded by the utility; attach the board test passport.'};
    const tests=['TEST','VBE','WALK','RANDOM','MARCH'],statuses=['PASS','FAIL','SKIP','ERROR','ABORT'];
    const num=(s,base=10)=>{if(!(base===16?/^[0-9a-f]+$/i:/^\d+$/).test(s))throw Error('Некорректное число в DOS-логе');return parseInt(s,base);};
    for(const line of text.split(/\r?\n/)){
      const a=line.split(',');
      if(a[0]==='RESULT'){
        if(a.length!==10||![...tests,'MODETEST'].includes(a[1])||!statuses.includes(a[9]))throw Error('Неверная запись RESULT');
        r.results.push({test:a[1],cycle:num(a[2]),mode:num(a[3],16),bank:num(a[4],16),offset:num(a[5],16),expected:num(a[6],16),actual:num(a[7],16),errors:num(a[8]),status:a[9]});
      }else if(a[0]==='MODE'){
        if(a.length!==7||!['AVAILABLE','UNSUPPORTED','QUERY_FAILED'].includes(a[6]))throw Error('Неверная запись MODE');
        r.modes.push({mode:num(a[1],16),width:num(a[2]),height:num(a[3]),bpp:num(a[4]),attributes:num(a[5],16),status:a[6]});
      }else if(a[0]==='SUMMARY'){
        if(a.length!==5||r.summary)throw Error('Нужен один полный лог одной команды');
        r.summary={completed_burn_cycles:num(a[1]),mismatching_words:num(a[2]),bios_ticks:num(a[3]),exit_code:num(a[4])};
      }else if(['BANK','BIT','ERROR'].includes(a[0])){
        if(a.length!==(a[0]==='ERROR'?6:4)||!tests.includes(a[1]))throw Error('Неверная статистика ошибок');
        if(a[0]==='ERROR'){
          const e={test:a[1],bank:num(a[2],16),offset:num(a[3],16),expected:num(a[4],16),actual:num(a[5],16)};
          if(e.bank>=64||e.offset>=65536||e.offset%2||e.expected>=65536||e.actual>=65536)throw Error('Ошибка вне диапазона памяти');r.error_samples.push(e);
        }else{
          const key=a[0]==='BANK'?'bank':'bit',n=num(a[2],key==='bank'?16:10),errors=num(a[3]);
          if(n>=(key==='bank'?64:16)||!errors)throw Error('Неверная гистограмма');
          r[key==='bank'?'bank_errors':'bit_errors'].push({test:a[1],[key]:n,errors});
        }
      }
    }
    if(!r.summary||r.summary.exit_code>5)throw Error('Нет корректной SUMMARY: лог оборван или устарел');
    r.summary.elapsed_seconds_approx=Math.round(r.summary.bios_ticks/18.2065*1000)/1000;
    return r;
  }
  const bytes64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
  const base64=bytes=>{let s='';for(let i=0;i<bytes.length;i+=8192)s+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(s);};
  const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
  const canonical=v=>JSON.stringify(v,(_,x)=>x&&typeof x==='object'&&!Array.isArray(x)?Object.fromEntries(Object.keys(x).sort().map(k=>[k,x[k]])):x);
  const normalizedReport=r=>({bank_errors:[],bit_errors:[],error_samples:[],...r});
  async function validate(p,template,spec){
    if(new TextEncoder().encode(JSON.stringify(p,null,2)).length>60*1024*1024)throw Error('Паспорт больше 60 MiB: удалите или уменьшите вложения');
    if(p.format!==template.format||p.revision!==template.revision)throw Error('Не тот формат или ревизия паспорта');
    Assembly.normalize(spec,p.configuration);
    if(!['UNTESTED','IN_PROGRESS','REVIEWED'].includes(p.qualification))throw Error('Неверное состояние паспорта');
    if(!Array.isArray(p.checks)||p.checks.length!==template.checks.length||new Set(p.checks.map(c=>c.id)).size!==template.checks.length)throw Error('Неверный список проверок');
    for(const c of p.checks){
      if(!template.checks.some(t=>t.id===c.id)||!['NOT_RUN','PASS','FAIL','SKIP'].includes(c.status))throw Error('Неверная проверка');
      if(c.status!=='NOT_RUN'&&!c.measured&&!c.notes&&!c.evidence?.length)throw Error(c.id+': укажите измерение, пояснение или материал');
    }
    if(p.qualification==='REVIEWED'&&(!['board_id','date','operator','review_notes'].every(k=>typeof p[k]==='string'&&p[k].trim())||p.checks.some(c=>c.status==='NOT_RUN')))throw Error('Для REVIEWED нужны идентификатор, дата, проверяющий, заключение и завершённые проверки');
    for(const d of p.diagnostics){
      if(!['hardware','emulator'].includes(d.environment)||![0,1].includes(d.bank))throw Error('Укажите среду и физический банк');
      if(!d.data_base64)throw Error('В логе нет встроенных байтов. Добавьте исходный TXT в браузере либо проверяйте внешний файл через passport.py');
      const b=bytes64(d.data_base64),text=new TextDecoder('windows-1252').decode(b);
      if(await digest(b)!==d.sha256||canonical(parse(text))!==canonical(normalizedReport(d.report)))throw Error('Хеш или содержимое DOS-лога не совпадает');
    }
    const ids=new Set();
    for(const a of p.attachments||[]){
      if(ids.has(a.id)||!template.checks.some(c=>c.id===a.check_id)||!['image/png','image/jpeg','image/webp','application/pdf'].includes(a.mime))throw Error('Неверное вложение');ids.add(a.id);
      const b=bytes64(a.data_base64);if(b.length>10*1024*1024||await digest(b)!==a.sha256)throw Error('Повреждённое вложение');
    }
    return p;
  }
  root.Passport={parse,bytes64,base64,digest,validate};
})(typeof window==='undefined'?globalThis:window);
