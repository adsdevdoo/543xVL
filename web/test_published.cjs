/* Real HTTP navigation, library hash check and downloaded browser ZIP validation. */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('fs'),path=require('path'),assert=require('assert'),{execFileSync}=require('child_process');
(async()=>{const root=path.resolve(__dirname,'..'),out=path.join(root,'release/generated/live-browser');fs.mkdirSync(out,{recursive:true});const version=JSON.parse(fs.readFileSync(path.join(root,'release/version.json'))),base='https://adsdevdoo.github.io/543xVL/';
const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{})});
try{const page=await browser.newPage({viewport:{width:1400,height:1000}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
await page.goto(base+'?verify='+version.tag);assert((await page.locator('body').innerText()).includes(version.tooling_version));assert((await page.locator('body').innerText()).includes('замена не обязательна'));assert.equal(await page.locator('.card').count(),24);
await page.screenshot({path:path.join(out,'home.png'),fullPage:true});await page.setViewportSize({width:390,height:844});assert(!await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth));await page.setViewportSize({width:1400,height:1000});
for(const name of ['registers','routing','simulations','cam-connectivity','tolerances','bootdisk','memory-paths','memory-faults','bus-logic','placement','compare']){const response=await page.goto(base+name+'.html');assert(response.ok());assert((await page.title()).includes('543xVL'));}
await page.goto(base+'registers.html');await page.setInputFiles('#reg-file',path.join(root,'emulator/evidence/gd5434-vlb/regs.txt'));assert((await page.locator('#reg-readable').innerText()).includes('50.114'));
await page.goto(base+'kit.html');assert.equal(await page.locator('#dram').inputValue(),'samsung');await page.click('#fetch-library');await page.waitForFunction(()=>document.querySelector('#library-status').textContent.startsWith('Проверена'),null,{timeout:180000});
const [download]=await Promise.all([page.waitForEvent('download'),page.click('#generate')]);const zip=path.join(out,'samsung.zip');await download.saveAs(zip);execFileSync(process.env.PYTHON||'python',[path.join(root,'release/verify_bundle.py'),zip],{stdio:'inherit'});
assert.deepEqual(errors,[]);fs.writeFileSync(path.join(out,'check.json'),JSON.stringify({status:'PASS',tag:version.tag,checks:['24 tools','mobile layout','six new pages','real register capture','downloaded hash-checked library','generated Samsung kit manifest','no JS exceptions']},null,2));console.log('PASS: live site and downloaded browser kit');
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exit(1)});
