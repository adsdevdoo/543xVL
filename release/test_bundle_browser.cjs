/* Exercise the actual extracted kits, offline preset, CSV export and local PDF links. */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('fs'),os=require('os'),path=require('path'),assert=require('assert');
const {spawnSync}=require('child_process'),{pathToFileURL,fileURLToPath}=require('url');
(async()=>{
 const archives=process.argv.slice(2);assert(archives.length,'Pass configuration ZIPs');
 const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{})});
 const checks=[];
 try{for(const archive of archives){
   const dir=fs.mkdtempSync(path.join(os.tmpdir(),'543xvl-kit-'));
   const script="import sys;from pathlib import Path;from zipfile import ZipFile;sys.path.insert(0,'release');from verify_bundle import verify;verify(sys.argv[1]);ZipFile(sys.argv[1]).extractall(sys.argv[2])";
   const unpack=spawnSync(process.env.PYTHON||'python',['-c',script,path.resolve(archive),dir],{cwd:path.join(__dirname,'..'),encoding:'utf8'});
   assert.equal(unpack.status,0,unpack.stderr);
   const c=JSON.parse(fs.readFileSync(path.join(dir,'configuration.json'),'utf8')).configuration;
   const context=await browser.newContext(),page=await context.newPage(),errors=[];
   page.on('pageerror',e=>errors.push(String(e)));await page.route(/^https?:/,r=>r.abort());
   await page.addInitScript(()=>localStorage.setItem('543xVL:last:006',JSON.stringify({options:{rom:'dip'},build:'old configuration'})));
   await page.goto(pathToFileURL(path.join(dir,'assembly.html')).href);
   assert.equal(await page.inputValue('#rom'),c.rom);assert.equal(await page.inputValue('#u7'),c.u7);assert.equal(await page.inputValue('#dram'),c.dram);
   assert.equal(await page.isChecked('#dual_bios'),c.dual_bios);assert.equal(await page.inputValue('#bank_select'),c.bank_select);
   const [download]=await Promise.all([page.waitForEvent('download'),page.click('#purchase')]);
   const downloaded=path.join(dir,'download.csv');await download.saveAs(downloaded);
   assert.equal(fs.readFileSync(downloaded,'utf8'),fs.readFileSync(path.join(dir,'purchase.csv'),'utf8'));
   await page.fill('#search','R103');await page.getByRole('button',{name:'R103',exact:true}).click();
   const link=await page.locator('#details a').first().getAttribute('href');
   assert(fs.existsSync(fileURLToPath(new URL(link,pathToFileURL(path.join(dir,'assembly.html'))))));
   for(const choice of ['samsung','mosel']){
     await page.selectOption('#dram',choice);await page.fill('#search','U2');
     await page.locator('#parts').getByRole('button',{name:'U2',exact:true}).click();
     const pdf=await page.locator('#details a').first().getAttribute('href');
     assert(pdf.includes(choice==='mosel'?'V53C16256SH':'KM416C256B'));
     assert(fs.existsSync(fileURLToPath(new URL(pdf,pathToFileURL(path.join(dir,'assembly.html'))))));
   }
   assert.deepEqual(errors,[]);await context.close();checks.push({archive:path.basename(archive),preset:true,purchase_csv:true,offline_pdf:true,both_dram_pdfs:true});
 }}finally{await browser.close()}
 const output=path.dirname(path.resolve(archives[0]));fs.writeFileSync(path.join(output,'kit-browser.json'),JSON.stringify({status:'PASS',checks},null,2)+'\n');
 console.log('PASS: extracted kit presets override saved defaults; CSVs and offline datasheet links match');
})().catch(e=>{console.error(e);process.exit(1)});
