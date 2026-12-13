(function(root){
  'use strict';
  const sha=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('');
  function bank(bytes){
    const declared=(bytes[2]||0)*512,signature=bytes[0]===0x55&&bytes[1]===0xaa;
    const checksum=declared>0&&declared<=bytes.length?bytes.subarray(0,declared).reduce((a,b)=>(a+b)&255,0):null;
    const strings=Array.from(new TextDecoder('windows-1252').decode(bytes).matchAll(/[\x20-\x7e]{8,}/g),m=>({offset:m.index,text:m[0].slice(0,180)})).slice(0,40);
    return {bytes:bytes.length,signature,declared_bytes:declared,checksum,valid_32k:bytes.length===32768&&signature&&declared===32768&&checksum===0,strings};
  }
  async function inspect(bytes,known={}){
    if(![32768,65536].includes(bytes.length))throw Error('Ожидается образ 32 или 64 KiB (32768 / 65536 байт).');
    const result={format:'543xvl-rom-inspection-1',bytes:bytes.length,sha256:await sha(bytes),banks:[],physical_hardware_tested:false};
    for(let offset=0;offset<bytes.length;offset+=32768){const b=bytes.slice(offset,offset+32768),hash=await sha(b);result.banks.push({...bank(b),offset,sha256:hash,known_image:known[hash]||'Неизвестный образ; checksum не подтверждает совместимость.'});}
    result.identical_banks=bytes.length===65536&&bytes.subarray(0,32768).every((v,i)=>v===bytes[i+32768]);return result;
  }
  function requireBank(bytes){if(!bank(bytes).valid_32k)throw Error('Нужен ровно 32 KiB ROM с 55 AA, длиной 0x40 и суммой байтов 00.');return bytes;}
  function pack(first,second=first){requireBank(first);requireBank(second);const b=new Uint8Array(65536);b.set(first);b.set(second,32768);return b;}
  function extract(bytes,index){if(![32768,65536].includes(bytes.length)||!Number.isInteger(index)||index<0||index>=bytes.length/32768)throw Error('Банк отсутствует');return requireBank(bytes.slice(index*32768,(index+1)*32768));}
  async function compare(a,b){
    if(a.length>65536||b.length>65536)throw Error('Максимум 64 KiB');
    const ranges=[];let changed=0,start=null;
    for(let i=0;i<Math.max(a.length,b.length);i++){
      if(a[i]!==b[i]){changed++;if(start===null)start=i;}else if(start!==null){ranges.push({start,end:i-1,bytes:i-start});start=null;}
    }
    if(start!==null)ranges.push({start,end:Math.max(a.length,b.length)-1,bytes:Math.max(a.length,b.length)-start});
    return {format:'543xvl-rom-diff-1',identical:changed===0,a_bytes:a.length,b_bytes:b.length,a_sha256:await sha(a),b_sha256:await sha(b),changed_bytes:changed,ranges};
  }
  root.ROMTools={sha,bank,inspect,requireBank,pack,extract,compare};
})(typeof window==='undefined'?globalThis:window);
