const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:900}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
const url=process.argv[2];await p.goto(url,{waitUntil:'load'});await p.waitForTimeout(2500);
await p.screenshot({path:process.argv[3]});
for(const v of ['find','about','table']){await p.click('.views button[data-v="'+v+'"]');await p.waitForTimeout(500)}
await p.click('.views button[data-v="map"]');
await p.evaluate(()=>{const n=NT.find(x=>x.gr&&x.gr[0]==1);openNta(n,n._l)});await p.waitForTimeout(500);await p.screenshot({path:process.argv[3].replace('.png','_nta.png')});
await p.evaluate(()=>openCong(D.cong.find(c=>c.p=='address'),true));await p.waitForTimeout(900);await p.screenshot({path:process.argv[3].replace('.png','_card.png')});
console.log('errors',JSON.stringify(errs));await b.close()})();
