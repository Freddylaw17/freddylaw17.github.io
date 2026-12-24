const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:850}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
const path=process.argv[2]||'jerusalem/';
await p.goto('http://localhost:8765/'+path,{waitUntil:'networkidle'});await p.waitForTimeout(1500);
await p.screenshot({path:'/tmp/jlm/s_map.png'});
for(const v of ['find','about']){const bt=await p.$(`[data-go="${v}"], [data-v="${v}"]`); if(bt){await bt.click().catch(()=>{});await p.waitForTimeout(500);await p.screenshot({path:`/tmp/jlm/s_${v}.png`,fullPage:false})}}
console.log('errors',JSON.stringify(errs));
const t=await p.evaluate(()=>document.querySelector('#findIn')?.innerText.slice(0,1500));console.log(t);
await b.close()})();
