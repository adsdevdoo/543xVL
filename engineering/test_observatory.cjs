const assert=require('assert'),fs=require('fs'),path=require('path'),os=require('os'),{pathToFileURL}=require('url');
const regs=require('./register-engine.js'),fit=require('./tolerance-engine.js');
const root=path.resolve(__dirname,'..');
for(const gpu of ['5430','5434']){
 const raw=fs.readFileSync(path.join(root,'emulator/evidence/gd'+gpu+'-vlb/regs.txt'),'utf8'),r=regs.parse(raw),d=regs.decode(r,gpu,31.469);
 assert.equal(d.memory_interface_bits,64);assert.equal(d.effective_bandwidth_bits,gpu==='5434'?64:32);assert(Math.abs(d.mclk_mhz-50.11363)<.00001);assert.equal(d.refresh_check,'NUMERIC_BOUND_ONLY');
 assert.throws(()=>regs.parse(raw.replace('REGEND,RESTORED','')));assert.throws(()=>regs.parse(raw.replace(/SUMMARY,[^\r\n]+/,'SUMMARY,0,0,1,2')));
 assert.throws(()=>regs.parse(raw.replace('REG,SR,0F,18','REG,SR,0F,18\nREG,SR,0F,18')));
 assert.throws(()=>regs.decode(r,gpu==='5434'?'5430':'5434'));
 assert.equal(regs.decode({...r,CR11:64},gpu,10).refresh_check,'TOO_SLOW');
 assert.equal(regs.decode({...r,SR1F:0},gpu).mclk_mhz,null);
}
assert.equal(fit.clearance({}).clearance_mm,null);assert.equal(fit.clearance({hole:1.1,pin:.9,dx:0,dy:0,tx:0,ty:0}).status,'POSITIVE_IN_THIS_MODEL_ONLY');assert.equal(fit.clearance({hole:1,pin:.9,dx:.1,dy:0,tx:0,ty:0}).status,'INTERFERENCE_SCENARIO');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
(async()=>{const out=process.env.TEST_OUTPUT||path.join(os.tmpdir(),'543x-observatory');fs.mkdirSync(out,{recursive:true});const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{})});
try{const page=await browser.newPage(),errors=[];page.on('pageerror',e=>errors.push(String(e)));await page.route(/^https?:/,r=>r.abort());
for(const name of ['registers','routing','simulations','cam-connectivity','tolerances','bootdisk']){
 await page.goto(pathToFileURL(path.join(root,'engineering',name+'.html')).href);
 if(name==='registers'){await page.setInputFiles('#reg-file',path.join(root,'emulator/evidence/gd5434-vlb/regs.txt'));await page.waitForFunction(()=>document.querySelector('#reg-readable').textContent.includes('50.114'),null,{timeout:10000});assert((await page.locator('#reg-readable').textContent()).includes('50.114'));const [download]=await Promise.all([page.waitForEvent('download'),page.click('#reg-export')]);await download.saveAs(path.join(out,'registers.json'));assert.equal(JSON.parse(fs.readFileSync(path.join(out,'registers.json'))).gpu,'5434');await page.fill('#dump','bad');await page.click('#decode');assert(await page.locator('#reg-export').isDisabled());}
 if(name==='routing'){await page.fill('#filter','/MD0');assert(await page.locator('#routes tbody tr:visible').count()>0);assert(await page.locator('#routes tbody tr:visible').count()<145);}
 if(name==='simulations'){assert(await page.locator('#wave polyline').getAttribute('points'));await page.selectOption('#case','13');assert((await page.locator('#case-summary').textContent()).includes('vdd'));}
 if(name==='tolerances'){await page.click('#calculate-fit');assert((await page.locator('#fit-result').textContent()).includes('MISSING_TOLERANCES'));for(const[k,v]of Object.entries({hole:1.1,pin:.9,dx:0,dy:0,tx:0,ty:0}))await page.fill('#'+k,String(v));await page.click('#calculate-fit');assert((await page.locator('#fit-result').textContent()).includes('POSITIVE_IN_THIS_MODEL_ONLY'));}
 await page.setViewportSize({width:390,height:844});assert(!await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),name+' mobile overflow');await page.screenshot({path:path.join(out,name+'-mobile.png'),fullPage:true});await page.setViewportSize({width:1280,height:900});
}
assert.deepEqual(errors,[]);console.log('PASS: register captures/errors, timing/refresh bounds, tolerance cases and six offline report pages');}finally{await browser.close();}})().catch(e=>{console.error(e);process.exit(1)});
