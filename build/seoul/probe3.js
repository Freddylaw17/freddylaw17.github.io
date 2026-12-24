const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
const tbl='DT_201004_O020029';
await p.goto('https://stat.eseoul.go.kr/statHtml/statHtml.do?orgId=201&tblId='+tbl,{waitUntil:'networkidle',timeout:90000});
const r=await p.evaluate(async(tbl)=>{const q=async(d)=>{const f=new URLSearchParams(Object.assign({searchCondition:'J',orgId:'201',tblId:tbl,dataOpt:'ko',language:'ko',pub:'',dbUser:'NSI_IN_201.',st:'',obj_var_id:'',up_itm_id:''},d));const x=await fetch('/statHtml/classDivSelect.do',{method:'POST',body:f,headers:{'Content-Type':'application/x-www-form-urlencoded'}});return await x.json()};
 const o={};for(const [i,l] of [['001001','1'],['001001','2'],['001001','3'],['001','1'],['001','2']]){const a=await q({itmId:i,lvl:l,objVarId:'A'});o[i+'_'+l]=a.result.slice(0,3).concat([a.result.length])}return o});
console.log(JSON.stringify(r).slice(0,1500));
await b.close();})();
