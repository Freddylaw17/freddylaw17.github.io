const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:850}});
const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()=='error')errs.push('CE '+m.text())});
const u=process.argv[2]||'http://localhost:8765/luanda/';
await p.goto(u,{waitUntil:'networkidle'});await p.waitForTimeout(2500);
await p.screenshot({path:'/tmp/lu/shot_map.png'});
for(const v of ['find','about','list']){await p.evaluate(v=>{location.hash='v='+v},v);await p.waitForTimeout(1200);await p.screenshot({path:'/tmp/lu/shot_'+v+'.png',fullPage:false});}
const t=await p.evaluate(()=>document.querySelector('#findIn')?.innerText.slice(0,1500));console.log(t);
console.log(errs.join('\n')||'no errors');await b.close()})();
