(function(root){'use strict';
function clearance(values){
 const keys=['hole','pin','dx','dy','tx','ty'];
 if(keys.some(k=>values[k]===null||values[k]===undefined||String(values[k]).trim()===''))return {status:'MISSING_TOLERANCES',clearance_mm:null};
 const v=Object.fromEntries(keys.map(k=>[k,Number(values[k])]));
 if(keys.some(k=>!Number.isFinite(v[k]))||['hole','pin','tx','ty'].some(k=>v[k]<0)||v.hole===0||v.pin===0)throw Error('Размеры должны быть положительными, допуски — неотрицательными');
 const result=(v.hole-v.pin)/2-Math.hypot(Math.abs(v.dx)+v.tx,Math.abs(v.dy)+v.ty);
 return {status:result<0?'INTERFERENCE_SCENARIO':'POSITIVE_IN_THIS_MODEL_ONLY',clearance_mm:result,inputs:v,physical_hardware_tested:false};
}
const api={clearance};if(typeof module!=='undefined')module.exports=api;root.FitTolerance=api;
})(typeof globalThis!=='undefined'?globalThis:this);
