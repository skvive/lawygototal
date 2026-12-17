'use strict';
const fields={"overtime":{"p":{"min":1,"max":10000000,"step":1},"n":{"min":0,"max":1000,"step":0.01}},"average":{"p":{"min":0,"max":1000000000000,"step":1},"n":{"min":1,"max":92,"step":1},"a":{"min":1,"max":100000000,"step":1}},"severance":{"p":{"min":1,"max":100000000,"step":1},"n":{"min":365,"max":36500,"step":1}},"vat":{"p":{"min":0,"max":1000000000000,"step":1}},"rent":{"p":{"min":0,"max":1000000000000,"step":1}}};
function referenceCalculate(id,v,confirmed){
 if(confirmed!==true||!Object.hasOwn(fields,id))throw Error('적용 조건 확인이 필요합니다.');
 const f=fields[id];if(Object.keys(v).length!==Object.keys(f).length)throw Error('입력 항목 확인');
 for(const [k,r] of Object.entries(f)){const x=v[k];if(!Number.isFinite(x)||x<r.min||x>r.max||Math.abs((x-r.min)/r.step-Math.round((x-r.min)/r.step))>.001)throw Error('입력 범위 확인');}
 let result;
 switch(id){case'overtime':result=v.p*v.n*1.5;break;case'average':result=Math.max(v.p/v.n,v.a);break;case'severance':result=v.p*30*v.n/365;break;case'vat':result=v.p*1.1;break;case'rent':result=v.p*1.05;break;default:throw Error('지원하지 않는 계산');}
 if(!Number.isFinite(result)||result>Number.MAX_SAFE_INTEGER)throw Error('계산 범위 초과');
 return Math.round(result);
}
if(typeof module!=='undefined')module.exports={referenceCalculate};
if(typeof document!=='undefined')for(const box of document.querySelectorAll('[data-reference]')){
 const out=box.querySelector('output');const inputs=[...box.querySelectorAll('input[data-field]')];const consent=box.querySelector('[data-confirm]');
 const clear=()=>{out.textContent='조건을 확인한 뒤 계산하세요.'};for(const i of [...inputs,consent])i.addEventListener('input',clear);
 box.querySelector('button').addEventListener('click',()=>{try{if(!consent.checked)throw Error('적용 조건 확인이 필요합니다.');for(const i of inputs)if(!i.reportValidity())throw Error('입력 범위 확인');const v=Object.fromEntries(inputs.map(i=>[i.dataset.field,i.valueAsNumber]));out.textContent='참고값: '+referenceCalculate(box.dataset.reference,v,consent.checked).toLocaleString('ko-KR')+'원';}catch(e){out.textContent=e.message;}});
}