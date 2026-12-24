const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:900}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
const url=process.argv[2]||'http://localhost:8765/moscow/';
await p.goto(url,{waitUntil:'networkidle'});await p.waitForTimeout(1500);
await p.screenshot({path:'/tmp/mo/shot_map.png'});
for(const v of ['find','table','about']){await p.click(`button[data-v="${v}"]`);await p.waitForTimeout(700);await p.screenshot({path:`/tmp/mo/shot_${v}.png`});}
await p.click('button[data-v="map"]');await p.waitForTimeout(500);
const t=await p.evaluate(()=>{const c=D.cong[0];openCong(c,false);return document.querySelector('#card').innerText.slice(0,600)});
await p.waitForTimeout(500);await p.screenshot({path:'/tmp/mo/shot_card.png'});
const t2=await p.evaluate(()=>{openNta(NT.find(n=>n.gr&&n.gr[0]==1),{getBounds:()=>map.getBounds()});return document.querySelector('#card').innerText.slice(0,900)});
console.log(t);console.log('----');console.log(t2);console.log('ERRORS',JSON.stringify(errs));await b.close();})();
