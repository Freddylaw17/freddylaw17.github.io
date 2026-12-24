const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:900}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
const u=process.argv[2]||process.argv[2];
await p.goto(u,{waitUntil:'networkidle'});await p.waitForTimeout(2500);
await p.screenshot({path:'/tmp/cas/work/f1.png'});
await p.evaluate(()=>{const s=document.querySelector('#wm');s.value='road';s.dispatchEvent(new Event('change'))});await p.waitForTimeout(800);await p.screenshot({path:'/tmp/cas/work/f2.png'});
for(const v of ['find','about']){await p.click(`button[data-v="${v}"]`);await p.waitForTimeout(800);await p.screenshot({path:`/tmp/cas/work/f_${v}.png`,fullPage:false})}
await p.click('button[data-v="map"]');await p.evaluate(()=>openCong(D.cong[1],true));await p.waitForTimeout(1500);await p.screenshot({path:'/tmp/cas/work/f3.png'});
console.log('ERR',JSON.stringify(errs));await b.close()})();
