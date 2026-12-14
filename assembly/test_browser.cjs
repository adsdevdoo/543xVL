/* Optional integration test: npm install --no-save playwright; npx playwright install chromium.
 * CHROME_PATH selects an existing Chrome; PLAYWRIGHT_MODULE can select an existing package.
 * TEST_OUTPUT sets screenshot/download output; otherwise a temporary directory is used. */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const {pathToFileURL}=require('url'),path=require('path'),fs=require('fs'),os=require('os'),assert=require('assert');
const engine=require('./engine.js');
(async()=>{
 const output=process.env.TEST_OUTPUT||fs.mkdtempSync(path.join(os.tmpdir(),'543xvl-browser-'));fs.mkdirSync(output,{recursive:true});
 const browser=await chromium.launch({...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{}),headless:true});
 try{
 const context=await browser.newContext({viewport:{width:1600,height:1050}}),page=await context.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));await page.route(/^https?:/,route=>route.abort());
 const url=pathToFileURL(path.join(__dirname,'assembly.html')).href;
 await page.goto(url);await page.locator('#parts tr').first().waitFor();
 await page.screenshot({path:path.join(output,'map-desktop.png'),fullPage:true});
 await page.getByLabel('C1 установлено',{exact:true}).check();await page.reload();
 assert(await page.getByLabel('C1 установлено',{exact:true}).isChecked(),'Progress persistence');
 const [backup]=await Promise.all([page.waitForEvent('download'),page.click('#save-progress')]);
 const backupPath=path.join(output,'progress.json');await backup.saveAs(backupPath);
 await page.getByLabel('C1 установлено',{exact:true}).uncheck();
 await page.locator('#import-file').setInputFiles(backupPath);await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('восстановлены'));
 assert(await page.getByLabel('C1 установлено',{exact:true}).isChecked(),'Progress restore');
 const bad=JSON.parse(fs.readFileSync(backupPath));bad.source_hashes={};const badPath=path.join(output,'bad-progress.json');fs.writeFileSync(badPath,JSON.stringify(bad));
 await page.locator('#import-file').setInputFiles(badPath);await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('другой версии'));
 await page.selectOption('#rom','flash');await page.check('#dual_bios');await page.selectOption('#u7','ns');await page.fill('#boards','2');await page.locator('#boards').dispatchEvent('change');
 await page.selectOption('#dram','mosel');
 assert((await page.locator('#status').innerText()).includes('предварительный кандидат'));
 await page.fill('#search','V53C16256SHK50');assert.equal(await page.locator('#parts tr').count(),4);
 await page.locator('#parts').getByRole('button',{name:'U2',exact:true}).click();
 assert(await page.locator('#details a[href*="mosel/V53C16256SH-1998.pdf"]').count());
 await page.screenshot({path:path.join(output,'map-mosel.png'),fullPage:true});
 await page.fill('#search','JP4');assert(await page.getByRole('button',{name:'JP4',exact:true}).count());
 await page.fill('#search','SW1');assert.equal(await page.getByRole('button',{name:'SW1',exact:true}).count(),0);assert.equal(await page.locator('#bank_select option').count(),1);
 await page.selectOption('#bank_select','jumper');
 await page.fill('#search','R103');assert((await page.locator('#parts').innerText()).includes('CRCW080510K0FKEAC'));
 const [purchase]=await Promise.all([page.waitForEvent('download'),page.click('#purchase')]);const csv=path.join(output,'purchase.csv');await purchase.saveAs(csv);
 const data=await page.evaluate(()=>JSON.parse(document.getElementById('assembly-data').textContent));
 const expected=engine.generate(data.spec,data.parts,{dram:'mosel',rom:'flash',dual_bios:true,u7:'ns',boards:2});
 assert.equal(fs.readFileSync(csv,'utf8'),'\ufeff'+engine.csv(expected,true),'Downloaded purchase CSV');
 await page.getByRole('button',{name:'R103',exact:true}).click();await page.click('#focus');
 assert.equal(await page.locator('#back').getAttribute('aria-pressed'),'true','Backside part selection');
 await page.screenshot({path:path.join(output,'map-detail.png'),fullPage:true});
 await page.selectOption('#gpu','5430');assert(await page.locator('#purchase').isDisabled());
 await page.fill('#gpu_mpn','CL-GD5430-QC-TEST');assert(!await page.locator('#purchase').isDisabled());
 await page.selectOption('#rom','plcc');assert(!await page.isChecked('#dual_bios')&&!await page.isChecked('#socket'));
 await page.selectOption('#gpu','5434');await page.selectOption('#rom','dip');await page.selectOption('#u7','dw');await page.fill('#search','');
 await page.click('#front');await page.click('#fit');
 // The overlapping omitted PLCC outline must not steal clicks from the active DIP.
 const hit=await page.locator('rect.footprint[data-ref="U8"]').boundingBox();await page.mouse.click(hit.x+hit.width/2,hit.y+hit.height/2);
 assert((await page.locator('#details h2').innerText()).startsWith('U8 ·'));
 // A selected U8 pin must expose its exact physical net, including DNP alternatives.
 await page.locator('#details button[data-pin="1"]').click();
 const bankNet=await page.locator('#net-search').inputValue();assert(bankNet.includes('ROM_BANK'));
 for(const endpoint of ['U8.1','JP4.1'])assert.equal(await page.locator(`[data-endpoint="${endpoint}"]`).count(),1);
 assert((await page.locator('[data-endpoint="JP4.1"]').innerText()).includes('DNP'));
 await page.click('[data-endpoint="JP4.1"]');
 const jp4pad=page.locator('.pad-hit[data-ref="JP4"][data-pad="1"]');
 await jp4pad.click();assert.equal(await page.locator('#net-search').inputValue(),bankNet);
 await page.click('#back');assert(await page.locator('.net-pad').count()>0);
 await page.fill('#net-search','GND');await page.click('#net-find');
 const groundPads=data.nets.GND.filter(p=>p.side==='B'||p.through);assert.equal(await page.locator('.net-pad').count(),groundPads.length);
 assert(await page.locator('[data-endpoint="TP2.1"]').count());
 await page.selectOption('#copper-layer','both');
 assert.equal(await page.locator('.copper-track').count(),data.copper.tracks.filter(t=>t.net==='GND').length);
 assert.equal(await page.locator('.copper-zone').count(),data.copper.zones.filter(t=>t.net==='GND').length);
 await page.uncheck('#copper-zones');assert.equal(await page.locator('.copper-zone').count(),0);
 await page.check('#all-copper');assert.equal(await page.locator('.copper-track').count(),data.copper.tracks.length);
 assert.equal(await page.locator('.copper-via').count(),data.copper.vias.length);
 await page.selectOption('#copper-layer','F');assert.equal(await page.locator('.copper-track').count(),data.copper.tracks.filter(t=>t.side==='F').length);
 await page.uncheck('#all-copper');await page.check('#copper-zones');await page.selectOption('#copper-layer','view');
 await page.click('#net-clear');assert.equal(await page.locator('.net-pad').count(),0);
 await page.click('#front');await page.click('#fit');
 await page.setViewportSize({width:390,height:844});await page.screenshot({path:path.join(output,'map-mobile.png'),fullPage:true});
 assert(!await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),'Mobile overflow');
 const blocked=await browser.newContext();await blocked.addInitScript(()=>{Storage.prototype.setItem=()=>{throw Error('blocked')};Storage.prototype.getItem=()=>{throw Error('blocked')}});
 const other=await blocked.newPage();await other.goto(url);assert((await other.locator('#status').innerText()).includes('не сохраняет'));
 assert(!await other.locator('#purchase').isDisabled(),'Blocked storage must not block export');
 assert.deepEqual(errors,[]);
 const crypto=require('crypto'),sha=file=>crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
 fs.writeFileSync(path.join(__dirname,'browser-check.json'),JSON.stringify({revision:'007',status:'PASS',
   html_sha256:sha(path.join(__dirname,'assembly.html')),test_sha256:sha(__filename),browser:await browser.version(),
   checks:['offline file loading','localStorage persistence','progress backup/restore','foreign backup rejected','purchase CSV matches engine',
     'matched Mosel quad and datasheet','JP4 only; removed SW1 absent','pin/net picking','ROM_BANK endpoints include DNP','backside GND pad count','all track/via counts','copper layer filter','zone toggle','clear net selection','backside selection','overlapping DIP/PLCC selection','blocked storage','390px mobile layout','no page errors']},null,2)+'\n');
 console.log('PASS: offline UI, persistence/backup/restore, incompatible backup, matching CSV, variant dependencies, backside/overlap selection, blocked storage and mobile layout.');
 console.log(output);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
