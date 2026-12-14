(function(root){
  'use strict';
  const enc=new TextEncoder(),dec=new TextDecoder(),bytes=s=>enc.encode(s),json=v=>bytes(JSON.stringify(v,null,2)+'\n'),parse=b=>JSON.parse(dec.decode(b));
  async function library(raw,expected){
    if(raw.length!==expected.bytes||await ROMTools.sha(raw)!==expected.sha256)throw Error('Библиотека относится к другой версии страницы или повреждена (SHA-256).');
    const files=await KitZip.unzip(raw),recipe=parse(files['LIBRARY.json']);
    if(recipe.format!=='543xvl-kit-library-1'||recipe.tooling_version!=='1.8.0'||Object.keys(files).length!==Object.keys(recipe.files).length+1)throw Error('Неполная библиотека');
    for(const[n,entry]of Object.entries(recipe.files))if(!files[n]||files[n].length!==entry.bytes||await ROMTools.sha(files[n])!==entry.sha256)throw Error('Повреждён файл библиотеки: '+n);
    return {files,recipe};
  }
  function replaceData(html,id,transform){const pattern=new RegExp('(<script id="'+id+'" type="application/json">)([\\s\\S]*?)(</script>)');if(!pattern.test(html))throw Error('Не найден встроенный конфиг '+id);return html.replace(pattern,(_,a,b,c)=>a+JSON.stringify(transform(JSON.parse(b))).replace(/</g,'\\u003c')+c);}
  async function build(lib,spec,parts,options,bank0=null,bank1=null){
    const result=Assembly.generate(spec,parts,options),c=result.configuration;
    if(bank1&&!(c.rom==='flash'&&c.dual_bios))throw Error('Отдельный банк 1 требует Flash с двумя банками');
    const first=ROMTools.requireBank(bank0||lib.files['base/rom/bank0.bin']),second=ROMTools.requireBank(bank1||first),image=c.rom==='flash'?ROMTools.pack(first,second):first,files=Object.create(null);
    for(const[n,b]of Object.entries(lib.files))if(n.startsWith('base/'))files[n.slice(5)]=b;
    for(const[n,h]of Object.entries(lib.recipe.document_variants[c.u7]))files[n]=lib.files['objects/'+h];
    files['purchase.csv']=bytes('\ufeff'+Assembly.csv(result,true));files['population.csv']=bytes('\ufeff'+Assembly.csv(result));files['configuration.json']=json(result);
    const placements=Placement.select(result,parse(files['assembly/placement-data.json']));files['manufacturing/placement/placement.json']=json(placements);files['manufacturing/placement/cpl-smd.csv']=bytes(Placement.csv(placements.rows,true));files['manufacturing/placement/assembly-coordinates.csv']=bytes(Placement.csv(placements.rows));
    files['rom/program.bin']=image;files['rom/bank0.bin']=first;if(c.rom==='flash')files['rom/bank1.bin']=second;else delete files['rom/bank1.bin'];
    const imageHash=await ROMTools.sha(image);files['rom/image.json']=json({program_bytes:image.length,sha256:imageHash,bank0_sha256:await ROMTools.sha(first),bank1_sha256:c.rom==='flash'?await ROMTools.sha(second):null,source:bank0?'custom unqualified image':'rebuilt Alpine 1.10B VL/ISA',bank1_source:bank1?'custom unqualified image':'duplicate bank 0',physical_hardware_tested:false,programming:'External programmer, correct exact device profile, whole-device readback comparison.'});
    for(const n of Object.keys(files))if(/^manufacturing\/543xVL-007-U7-.*\.zip$/.test(n))delete files[n];files['manufacturing/'+result.gerber]=lib.files['gerber/'+result.gerber];
    const key=lib.recipe.stencil_fields.map(k=>typeof c[k]==='boolean'?Number(c[k]):c[k]).join('|'),stencil=lib.recipe.stencils[key];if(!stencil)throw Error('Нет проверенного трафарета для этой комплектации');
    for(const[n,h]of Object.entries(stencil))files['manufacturing/stencil/'+n]=lib.files['objects/'+h];
    const stencilReport=parse(files['manufacturing/stencil/stencil.json']);stencilReport.configuration=c;files['manufacturing/stencil/stencil.json']=json(stencilReport);
    const passport=parse(files['passport.json']);passport.configuration=c;files['passport.json']=json(passport);
    files['passport.html']=bytes(replaceData(dec.decode(files['passport.html']),'passport-data',d=>{d.template.configuration=c;return d;}));
    files['assembly.html']=bytes(replaceData(dec.decode(files['assembly.html']),'assembly-data',d=>{d.bundle_configuration=c;return d;}));
    const selector=c.dual_bios?'JP4: closed=bank 0, open=bank 1':'No bank selector; Flash defaults to upper bank 1';
    const values={dram_mpn:spec.dram_options[c.dram].mpn,dram_note:spec.dram_options[c.dram].note,gpu_mpn:c.gpu_mpn,rom:c.rom,u7:c.u7.toUpperCase(),boards:c.boards,gerber:result.gerber,r103:c.rom==='flash'?'10 kohm':'0 ohm',selector,r104:c.dual_bios?'1 kohm fitted':'omitted',image_bytes:image.length,rom_sha256:imageHash};
    files['START-HERE.md']=bytes(lib.recipe.start_template.replace(/\{\{([a-z0-9_]+)\}\}/g,(_,k)=>{if(!(k in values))throw Error('Unknown template field');return String(values[k]);}));
    const manifest={...lib.recipe.base_manifest,configuration:c,files:{}};
    for(const n of Object.keys(files).sort())manifest.files[n]={sha256:await ROMTools.sha(files[n]),bytes:files[n].length};
    files['MANIFEST.json']=json(manifest);let sums='';for(const n of Object.keys(files).sort())sums+=(await ROMTools.sha(files[n]))+'  '+n+'\n';files['SHA256SUMS']=bytes(sums);
    return {files,manifest,result,zip:KitZip.zip(files)};
  }
  root.KitBuilder={library,build,replaceData};
})(typeof window==='undefined'?globalThis:window);
