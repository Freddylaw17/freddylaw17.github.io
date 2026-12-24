// usage: node stat.js TBLID out.csv [periodCount]
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [tbl,out,pc]=process.argv.slice(2);const b=await chromium.launch();const ctx=await b.newContext({acceptDownloads:true});const p=await ctx.newPage();
p.on('dialog',d=>{console.log('dialog',d.message());d.accept()});
await p.goto('https://stat.eseoul.go.kr/statHtml/statHtml.do?orgId=201&tblId='+tbl,{waitUntil:'networkidle',timeout:120000});
console.log(await p.evaluate(()=>$('#tblNm').val()));
const ids=await p.evaluate(()=>[...document.querySelectorAll('input[id^=classLvlAllChk]')].filter(e=>!e.checked).map(e=>e.id));
for(const id of ids){await p.evaluate(id=>{const e=document.getElementById(id);e.click()},id);await p.waitForLoadState('networkidle');await p.waitForTimeout(1500)}
const info=await p.evaluate((PRD)=>{fn_searchCond();if(PRD){const fl=JSON.parse(form.fieldList.value);fl.forEach(f=>{if(f.targetId=='PRD')f.prdValue=PRD});form.fieldList.value=JSON.stringify(fl)}const fl=JSON.parse(form.fieldList.value);const c={};fl.forEach(f=>c[f.targetId]=(c[f.targetId]||0)+1);return [c,fl.filter(f=>f.targetId=='PRD')]},process.env.PRD||'');
console.log(JSON.stringify(info));
const res=await p.evaluate(async()=>{form.view.value='csv';form.viewSubKind.value='2_7_2';form.itemMultiply.value=g_itemMultiply;form.dimCo.value=g_dimCo;form.viewKind.value='2';
 const r=await fetch('/statHtml/makeLarge.do',{method:'POST',body:$('#ParamInfo').serialize(),headers:{'Content-Type':'application/x-www-form-urlencoded; charset=UTF-8'}});const t=await r.text();return t});
console.log(res.slice(0,300));
const file=JSON.parse(res).file;
const [dl]=await Promise.all([p.waitForEvent('download',{timeout:120000}),p.evaluate(f=>{form.action='/statHtml/downLarge.do?file='+f;form.target='_self';form.submit()},file)]);
await dl.saveAs(out);console.log('saved',out,fs.statSync(out).size);
await b.close();})().catch(e=>{console.error(e);process.exit(1)});
