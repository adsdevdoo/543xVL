/* Bounded ZIP reader (stored/deflated) and deterministic stored ZIP writer.
 * Uses the browser's native DecompressionStream; no remote JavaScript. */
(function(root){
  'use strict';
  const enc=new TextEncoder(),dec=new TextDecoder('utf-8',{fatal:true});
  const table=Uint32Array.from({length:256},(_,n)=>{for(let i=0;i<8;i++)n=n&1?0xedb88320^(n>>>1):n>>>1;return n>>>0;});
  function crc(b){let n=0xffffffff;for(const v of b)n=table[(n^v)&255]^(n>>>8);return(n^0xffffffff)>>>0;}
  function safe(name){return name&&!name.startsWith('/')&&!name.includes('\\')&&!name.includes(':')&&!name.includes('\0')&&!name.split('/').includes('..');}
  async function unzip(bytes){
    if(bytes.length>100*1024*1024)throw Error('ZIP больше 100 MiB');const d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);let end=-1;
    for(let i=bytes.length-22;i>=Math.max(0,bytes.length-65557);i--)if(d.getUint32(i,true)===0x06054b50){end=i;break;}
    if(end<0||d.getUint16(end+4,true)||d.getUint16(end+6,true))throw Error('Неподдерживаемый ZIP');
    const count=d.getUint16(end+10,true);if(count>4096)throw Error('Слишком много файлов');let pos=d.getUint32(end+16,true),total=0;const files=Object.create(null);
    for(let i=0;i<count;i++){
      if(d.getUint32(pos,true)!==0x02014b50)throw Error('Повреждённый каталог ZIP');
      const flags=d.getUint16(pos+8,true),method=d.getUint16(pos+10,true),expectedCRC=d.getUint32(pos+16,true),compressed=d.getUint32(pos+20,true),size=d.getUint32(pos+24,true),nl=d.getUint16(pos+28,true),el=d.getUint16(pos+30,true),cl=d.getUint16(pos+32,true),offset=d.getUint32(pos+42,true),name=dec.decode(bytes.subarray(pos+46,pos+46+nl));
      total+=size;if(total>300*1024*1024||size>100*1024*1024||flags&1||![0,8].includes(method)||!safe(name)||Object.hasOwn(files,name))throw Error('Небезопасный/неподдерживаемый ZIP');
      if(d.getUint32(offset,true)!==0x04034b50)throw Error('Повреждённый заголовок ZIP');const start=offset+30+d.getUint16(offset+26,true)+d.getUint16(offset+28,true);
      if(start+compressed>pos)throw Error('Повреждённые границы ZIP');let content=bytes.slice(start,start+compressed);
      if(method===8){const reader=new Blob([content]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader(),chunks=[];let length=0;while(true){const {value,done}=await reader.read();if(done)break;length+=value.length;if(length>size){await reader.cancel();throw Error('Распакованные данные превышают заявленный размер');}chunks.push(value);}content=new Uint8Array(length);let at=0;for(const c of chunks){content.set(c,at);at+=c.length;}}
      if(content.length!==size||crc(content)!==expectedCRC)throw Error('CRC/размер ZIP не совпадает: '+name);files[name]=content;pos+=46+nl+el+cl;
    }return files;
  }
  function zip(files){
    const local=[],central=[];let offset=0;const names=Object.keys(files).sort();
    for(const name of names){if(!safe(name))throw Error('Неверный путь ZIP');const n=enc.encode(name),b=files[name],checksum=crc(b),h=new Uint8Array(30+n.length),d=new DataView(h.buffer);d.setUint32(0,0x04034b50,true);d.setUint16(4,20,true);d.setUint16(6,0x800,true);d.setUint16(12,0x5d8d,true);d.setUint32(14,checksum,true);d.setUint32(18,b.length,true);d.setUint32(22,b.length,true);d.setUint16(26,n.length,true);h.set(n,30);local.push(h,b);
      const c=new Uint8Array(46+n.length),v=new DataView(c.buffer);v.setUint32(0,0x02014b50,true);v.setUint16(4,0x314,true);v.setUint16(6,20,true);v.setUint16(8,0x800,true);v.setUint16(14,0x5d8d,true);v.setUint32(16,checksum,true);v.setUint32(20,b.length,true);v.setUint32(24,b.length,true);v.setUint16(28,n.length,true);v.setUint32(38,0x81a40000,true);v.setUint32(42,offset,true);c.set(n,46);central.push(c);offset+=h.length+b.length;
    }
    const size=central.reduce((a,b)=>a+b.length,0),end=new Uint8Array(22),v=new DataView(end.buffer);v.setUint32(0,0x06054b50,true);v.setUint16(8,names.length,true);v.setUint16(10,names.length,true);v.setUint32(12,size,true);v.setUint32(16,offset,true);return new Blob([...local,...central,end],{type:'application/zip'});
  }
  root.KitZip={unzip,zip,crc};
})(typeof window==='undefined'?globalThis:window);
