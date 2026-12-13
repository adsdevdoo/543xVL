const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('fs'),path=require('path'),os=require('os'),assert=require('assert'),{pathToFileURL}=require('url'),{spawnSync}=require('child_process');
(async()=>{
 const root=path.resolve(__dirname,'..'),out=process.env.TEST_OUTPUT||fs.mkdtempSync(path.join(os.tmpdir(),'543xvl-workbench-'));fs.mkdirSync(out,{recursive:true});
 const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{})});
 try{
  const page=await browser.newPage({viewport:{width:1400,height:1000}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));await page.route(/^https?:/,r=>r.abort());
  await page.goto(pathToFileURL(path.join(root,'testing/passport.html')).href);
  await page.fill('[data-field=board_id]','UI-TEST-UNTESTED');
  await page.locator('#log-file').setInputFiles(path.join(root,'diagnostics/bin/failmarc.txt'));
  await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('прикреплён'));
  assert((await page.locator('#logs').innerText()).includes('emulator'));assert(await page.locator('#logs meter').count()>0);
  const image=path.join(out,'fixture.png');fs.writeFileSync(image,Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/l9sAAAAASUVORK5CYII=','base64'));
  await page.locator('#attachment-file').setInputFiles(image);await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('встроен'));
  const [download]=await Promise.all([page.waitForEvent('download'),page.click('#save')]);const passport=path.join(out,'passport-web.json');await download.saveAs(passport);
  const p=JSON.parse(fs.readFileSync(passport,'utf8'));assert.equal(p.qualification,'UNTESTED');assert(p.checks.every(c=>c.status==='NOT_RUN'));assert.equal(p.attachments.length,1);
  const checked=spawnSync(process.env.PYTHON||'python',[path.join(root,'testing/passport.py'),'validate',passport],{encoding:'utf8'});assert.equal(checked.status,0,checked.stderr);
  await page.reload();await page.locator('#load').setInputFiles(passport);await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('загружен'));assert.equal(await page.inputValue('[data-field=board_id]'),'UI-TEST-UNTESTED');
  await page.selectOption('[data-field=qualification]','REVIEWED');await page.click('#validate');assert((await page.locator('#status').innerText()).includes('Для REVIEWED'));
  p.attachments[0].sha256='0'.repeat(64);const bad=path.join(out,'bad-passport.json');fs.writeFileSync(bad,JSON.stringify(p));await page.locator('#load').setInputFiles(bad);await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('Повреждённое'));
  // JS and Python parse every published log identically, including first errors and histograms.
  for(const name of ['test','vbe','deep','walk','random','march','failtest','failwalk','failrand','failmarc','modetest','skip','abort']){
   const parsed=await page.evaluate(t=>Passport.parse(t),fs.readFileSync(path.join(root,'diagnostics/bin',name+'.txt'),'utf8'));
   assert.deepEqual(parsed,JSON.parse(fs.readFileSync(path.join(root,'diagnostics/bin',name+'.json'),'utf8')),name);
  }
  await page.screenshot({path:path.join(out,'passport-desktop.png'),fullPage:true});await page.setViewportSize({width:390,height:844});assert(!await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth));
  await page.goto(pathToFileURL(path.join(root,'compatibility/index.html')).href);assert(await page.locator('#empty').isVisible());assert.equal(await page.locator('#rows article').count(),0);
  await page.setViewportSize({width:1400,height:1000});await page.goto(pathToFileURL(path.join(root,'mechanical/viewer.html')).href);await page.screenshot({path:path.join(out,'mechanical-overview.png'),fullPage:true});await page.click('#connector');await page.screenshot({path:path.join(out,'mechanical-j1.png'),fullPage:true});
  assert.deepEqual(errors,[]);console.log('PASS: offline passport, raw evidence round-trip, CLI parity, corrupt attachment/review rejection, parser parity, mobile, empty compatibility matrix and 3D viewer');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
