const assert=require('assert'),fs=require('fs'),path=require('path'),os=require('os'),cp=require('child_process'),{pathToFileURL}=require('url');
const root=path.resolve(__dirname,'..'),read=n=>fs.readFileSync(path.join(root,n),'utf8');
require('./register-engine.js');const parser=require('./diagnostic-engine.js');
for(const gpu of ['5430','5434'])for(const cmd of ['bltext','bios']){
 const file=`emulator/evidence/gd${gpu}-vlb/${cmd}.txt`,raw=read(file),r=parser.parse(raw);
 const py=JSON.parse(cp.execFileSync(process.env.PYTHON||'python',['-c',"import sys,json;sys.path.insert(0,'diagnostics');from report import parse;from pathlib import Path;print(json.dumps(parse(Path(sys.argv[1]).read_text(encoding='cp437'))))",file],{cwd:root,encoding:'utf8'}));
 assert.deepEqual(r.results,py.results);assert.equal(r.summary.exit_code,0);assert.equal(r.summary.iterations,cmd==='bios'?14:64);
 const prefix=cmd==='bios'?'BIOSCASE,':'BLTCASE,';assert.throws(()=>parser.parse(raw.split(/\r?\n/).filter(l=>!l.startsWith(prefix)).join('\n')));
 assert.throws(()=>parser.parse(raw.replace(cmd==='bios'?'BIOSRESTORE,PASS':'BLTRESTORE,PASS',cmd==='bios'?'BIOSRESTORE,FAIL':'BLTRESTORE,FAIL')));
}
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
(async()=>{const output=process.env.TEST_OUTPUT||path.join(os.tmpdir(),'543x-validation');fs.mkdirSync(output,{recursive:true});const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{})});try{
 const page=await browser.newPage({viewport:{width:1280,height:900}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));await page.route(/^https?:/,r=>r.abort());
 for(const name of ['bus-timing','rom-trace','mutations','diagnostic-coverage']){
  await page.goto(pathToFileURL(path.join(root,'engineering',name+'.html')).href);
  if(name==='bus-timing'){assert((await page.locator('#conclusion').textContent()).includes('UNKNOWN_DIR_TIMING'));await page.selectOption('#scenario','assumed_guard');assert((await page.locator('#conclusion').textContent()).includes('NO_OVERLAP_IN_ASSUMED_MODEL'));await page.selectOption('#rom','flash');assert(await page.locator('#timeline rect').count()>0);}
  if(name==='rom-trace'){assert(await page.locator('#writes tr').count()>10);await page.selectOption('#gpu','5430');await page.selectOption('#register','SR16');assert((await page.locator('#writes').textContent()).includes('.ASM:'));const[d]=await Promise.all([page.waitForEvent('download'),page.click('#raw')]);await d.saveAs(path.join(output,'trace.gz'));assert.equal(require('crypto').createHash('sha256').update(fs.readFileSync(path.join(output,'trace.gz'))).digest('hex'),require('crypto').createHash('sha256').update(fs.readFileSync(path.join(root,'emulator/trace-evidence/gd5430/rom-io.csv.gz'))).digest('hex'));}
  if(name==='mutations'){assert.equal(await page.locator('#cases tr').count(),9);assert((await page.locator('#cases').textContent()).includes('coordinate mismatch'));}
  if(name==='diagnostic-coverage'){assert((await page.locator('#results').textContent()).includes('BLTEXT'));assert((await page.locator('#faults').textContent()).includes('INJECT_VGA_ERROR'));}
  const[d]=await Promise.all([page.waitForEvent('download'),page.click('#export')]);await d.saveAs(path.join(output,name+'.json'));JSON.parse(fs.readFileSync(path.join(output,name+'.json'),'utf8'));
  await page.screenshot({path:path.join(output,name+'-desktop.png'),fullPage:true});await page.setViewportSize({width:390,height:844});assert(!await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),name+' overflow');await page.screenshot({path:path.join(output,name+'-mobile.png'),fullPage:true});await page.setViewportSize({width:1280,height:900});
 }
 assert.deepEqual(errors,[]);console.log('PASS: four offline pages, trace download and real Python/JS diagnostic parity');
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exit(1)});
