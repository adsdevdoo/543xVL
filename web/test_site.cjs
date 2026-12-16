const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('fs'),path=require('path'),os=require('os'),assert=require('assert'),{pathToFileURL}=require('url');
(async()=>{
 const root=path.resolve(process.argv[2]||'release/generated/site'),out=process.env.TEST_OUTPUT||os.tmpdir();
 const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{})});
 try{const page=await browser.newPage({viewport:{width:1400,height:1000}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));await page.route(/^https?:/,r=>r.abort());
 await page.goto(pathToFileURL(path.join(root,'index.html')).href);assert.equal(await page.locator('.card').count(),28);
 assert.equal(await page.locator('#pcb-download').getAttribute('href'),'543xVL-007-PCB.zip');
 assert.equal(await page.locator('#board-versions tbody tr').count(),7);
 for(const row of await page.locator('#board-versions tbody tr').all()){
   const rev=await row.getAttribute('data-revision');assert(/00[1-7]/.test(rev));
   assert.equal(await row.locator('.revision-source').getAttribute('href'),'https://github.com/adsdevdoo/543xVL/tree/v'+rev);
   const gerber=await row.locator('.revision-gerber').getAttribute('href');
   assert.equal(gerber,rev==='007'?'543xVL-007-PCB.zip':'https://github.com/adsdevdoo/543xVL/raw/refs/tags/v'+rev+'/gerber/543xVL-'+rev+(rev==='001'?'.zip':'-U7-DW.zip'));
 }
 for(const href of await page.locator('a[href]').evaluateAll(xs=>xs.map(x=>x.getAttribute('href')))){if(!/^(https?:|#)/.test(href))assert(fs.existsSync(path.join(root,href)),href);}
 await page.screenshot({path:path.join(out,'site-desktop.png'),fullPage:true});await page.setViewportSize({width:390,height:844});assert(!await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth));await page.screenshot({path:path.join(out,'site-mobile.png'),fullPage:true});
 for(const name of ['assembly.html','passport.html','compatibility.html','mechanical/viewer.html','schematic.html','rom.html','troubleshooting.html','electrical.html','emulator.html','revision-diff.html','kit.html','registers.html','routing.html','simulations.html','cam-connectivity.html','tolerances.html','bootdisk.html','memory-paths.html','memory-faults.html','bus-logic.html','placement.html','compare.html','bus-timing.html','rom-trace.html','mutations.html','diagnostic-coverage.html']){await page.goto(pathToFileURL(path.join(root,name)).href);assert((await page.title()).includes('543xVL'));}
 assert.deepEqual(errors,[]);console.log('PASS: staged site local links, offline tools, desktop/mobile layout');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
