/* Offline functional tests for all seven tooling 1.3 additions. */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('fs'),path=require('path'),os=require('os'),assert=require('assert'),crypto=require('crypto'),{pathToFileURL}=require('url'),{execFileSync}=require('child_process');
const root=path.resolve(__dirname,'..'),out=process.env.TEST_OUTPUT||fs.mkdtempSync(path.join(os.tmpdir(),'543xvl-engineering-'));
const file=n=>path.join(root,n),json=n=>JSON.parse(fs.readFileSync(file(n))),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
async function download(page,selector,name){const [d]=await Promise.all([page.waitForEvent('download'),page.click(selector)]);const dest=path.join(out,name);await d.saveAs(dest);return dest;}
(async()=>{
 fs.mkdirSync(out,{recursive:true});const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{})});
 try{
 const page=await browser.newPage({viewport:{width:1450,height:1050}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));await page.route(/^https?:/,r=>r.abort());
 const open=async n=>page.goto(pathToFileURL(file(n)).href);
 await open('engineering/schematic.html');const pcb=page.frameLocator('#pcb');await page.waitForFunction(()=>document.querySelector('#pcb').dataset.ready==='1');
 await page.fill('#reference','U8');await page.click('#find-ref');await pcb.locator('#details h2').filter({hasText:'U8 ·'}).waitFor();
 await page.fill('#net','ROM_BANK');await page.click('#find-net');await page.waitForFunction(()=>document.querySelector('#net').value==='/ROM_BANK');
 assert.equal(await pcb.locator('#net-search').inputValue(),'/ROM_BANK');assert(await page.locator('.net-mark').count()>0);
 await pcb.locator('[data-endpoint="JP4.1"]').click();await page.waitForFunction(()=>document.querySelector('#reference').value==='JP4');
 await pcb.locator('#net-search').fill('GND');await pcb.locator('#net-find').click();await page.waitForFunction(()=>document.querySelector('#net').value==='GND');assert(await page.locator('.wire-mark').count()>0);
 await page.fill('#reference','U10');await page.click('#find-ref');assert.equal(await page.locator('.hit.active').count(),5,'All LS38 units including power');
 await page.click('#fit');await page.screenshot({path:path.join(out,'schematic-desktop.png'),fullPage:true});
 await page.setViewportSize({width:390,height:844});assert(!await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth));await page.screenshot({path:path.join(out,'schematic-mobile.png'),fullPage:true});await page.setViewportSize({width:1450,height:1050});
 console.log('PASS: bidirectional component/net cross-probing, 390 px layout');

 await open('engineering/rom.html');const vlb=fs.readFileSync(file('rom/rebuilt/alpine-1.10b-vlb.bin')),pci=fs.readFileSync(file('rom/rebuilt/alpine-1.10b-pci.bin'));
 await page.setInputFiles('#a',file('rom/rebuilt/alpine-1.10b-vlb.bin'));await page.setInputFiles('#b',file('rom/rebuilt/alpine-1.10b-pci.bin'));
 await page.waitForFunction(()=>document.querySelector('#b-report').textContent.includes('PCI'));
 await page.click('#compare');await page.waitForFunction(()=>!document.querySelector('#diff-export').disabled);
 const diff=JSON.parse(fs.readFileSync(await download(page,'#diff-export','rom-diff.json')));assert.equal(diff.changed_bytes,vlb.reduce((n,v,i)=>n+(v!==pci[i]),0));assert.equal(diff.a_sha256,sha(vlb));
 const packed=fs.readFileSync(await download(page,'#pack','packed.bin'));assert(packed.equals(Buffer.concat([vlb,vlb])));
 await page.setInputFiles('#a',{name:'readback.bin',mimeType:'application/octet-stream',buffer:packed});await page.waitForFunction(()=>document.querySelector('#a-report').textContent.includes('65536'));
 await page.selectOption('#bank-index','1');assert(fs.readFileSync(await download(page,'#extract','bank1.bin')).equals(vlb));
 const invalid=Buffer.from(packed);invalid[40000]^=1;
 const result=await page.evaluate(async({a,b})=>({diff:await ROMTools.compare(Uint8Array.from(a),Uint8Array.from(b)),invalid:await ROMTools.inspect(Uint8Array.from(b))}),{a:[...packed],b:[...invalid]});
 assert.equal(result.diff.changed_bytes,1);assert.equal(result.diff.ranges[0].start,40000);assert(!result.invalid.banks[1].valid_32k);
 await page.setInputFiles('#a',{name:'bad.bin',mimeType:'application/octet-stream',buffer:Buffer.alloc(32768)});await page.click('#pack');await page.locator('#status.error').waitFor();
 console.log('PASS: ROM diff, bank pack/extract, full readback and invalid checksum');

 await open('engineering/troubleshooting.html');const blank=JSON.parse(fs.readFileSync(await download(page,'#export-passport','wizard-blank.json')));assert.equal(blank.qualification,'UNTESTED');assert(blank.checks.every(c=>c.status==='NOT_RUN'));
 await page.selectOption('#answer','DEVIATION');await page.click('#export-passport');await page.locator('#status.error').waitFor();
 await page.fill('#note','Fixture observation only: connector position needs inspection.');
 const filled=await download(page,'#export-passport','wizard-notes.json'),passport=JSON.parse(fs.readFileSync(filled));assert.equal(passport.qualification,'IN_PROGRESS');assert(passport.checks.every(c=>c.status==='NOT_RUN'));assert(passport.checks.find(c=>c.id==='inspection').notes.includes('Fixture observation'));
 execFileSync(process.env.PYTHON||'python',[file('testing/passport.py'),'validate',filled],{stdio:'pipe'});
 await page.selectOption('#scenario','bank');assert((await page.locator('#probe').getAttribute('href')).includes('ref=R103'));
 await page.setViewportSize({width:390,height:844});assert(!await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth));await page.screenshot({path:path.join(out,'wizard-mobile.png'),fullPage:true});await page.setViewportSize({width:1450,height:1050});
 console.log('PASS: wizard preserves NOT_RUN and validates exported observations');

 await open('engineering/revision-diff.html');assert((await page.locator('#gerber').textContent()).includes('MATCH'));await page.selectOption('#layer','B.Silkscreen');await page.fill('#opacity','30');await page.locator('#opacity').dispatchEvent('input');assert.equal(await page.locator('#new').evaluate(e=>e.style.opacity),'0.3');
 assert(await page.locator('#old').evaluate(e=>e.complete&&e.naturalWidth>0));await page.screenshot({path:path.join(out,'revision-diff.png'),fullPage:true});
 await open('engineering/electrical.html');assert((await page.locator('body').textContent()).includes('REVIEW_REQUIRED'));await page.screenshot({path:path.join(out,'electrical.png'),fullPage:true});
 await open('engineering/emulator.html');assert.equal(await page.locator('details').count(),18);assert((await page.locator('body').textContent()).includes('GD5430'));

 await open('release/generated/browser-kit/kit.html');await page.setInputFiles('#library-file',{name:'wrong.zip',mimeType:'application/zip',buffer:Buffer.alloc(10)});assert(await page.locator('#generate').isDisabled());
 await page.setInputFiles('#library-file',file('release/generated/browser-kit/kit-library.zip'));await page.waitForFunction(()=>document.querySelector('#library-status').textContent.startsWith('Проверена'),null,{timeout:60000});assert(!await page.locator('#generate').isDisabled(),await page.locator('#status').textContent());
 await page.selectOption('#rom','flash');await page.check('#dual_bios');await page.selectOption('#bank_select','jumper');await page.selectOption('#u7','ns');await page.uncheck('#led');await page.fill('#boards','3');await page.locator('#boards').dispatchEvent('change');
 await page.selectOption('#dram','mosel');assert((await page.locator('#preview').innerText()).includes('Candidate only'));
 const flash=await download(page,'#generate','browser-flash.zip');execFileSync(process.env.PYTHON||'python',[file('engineering/check_kit_parity.py'),flash],{stdio:'inherit'});
 await page.selectOption('#rom','plcc');await page.selectOption('#u7','dw');await page.selectOption('#gpu','5430');assert(await page.locator('#generate').isDisabled());await page.fill('#gpu_mpn','CL-GD5430-QC-B');await page.uncheck('#eeprom');
 await page.selectOption('#dram','samsung');
 const plcc=await download(page,'#generate','browser-plcc.zip');execFileSync(process.env.PYTHON||'python',[file('engineering/check_kit_parity.py'),plcc],{stdio:'inherit'});
 await page.screenshot({path:path.join(out,'kit-desktop.png'),fullPage:true});await page.setViewportSize({width:390,height:844});assert(!await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth));await page.screenshot({path:path.join(out,'kit-mobile.png'),fullPage:true});
 assert.deepEqual(errors,[]);console.log('PASS: all engineering tools, offline operation, payload parity and no browser errors');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
