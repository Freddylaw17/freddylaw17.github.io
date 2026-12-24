const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const u of ['/santiago/','/santiago/es/']){const p=await b.newPage({viewport:{width:1400,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
await p.goto('http://localhost:8765'+u,{waitUntil:'networkidle'});await p.waitForTimeout(1500);
const t=await p.evaluate(()=>({n:document.querySelector('.notice').innerText.slice(0,250),cnt:document.querySelector('#count').innerText,fb:document.querySelector('#fb').options.length,fd:[...document.querySelector('#fd').options].map(o=>o.text).slice(0,14).join('|')}));
console.log(u,JSON.stringify(t),errs);
await p.screenshot({path:'/tmp/sc/shot_'+(u.includes('es')?'es':'en')+'.png'});
for(const v of ['find','table','about']){await p.click('button[data-v="'+v+'"]');await p.waitForTimeout(400)}
await p.click('button[data-v="find"]');await p.waitForTimeout(300);await p.screenshot({path:'/tmp/sc/find_'+(u.includes('es')?'es':'en')+'.png',fullPage:false});
await p.click('button[data-v="map"]');await p.waitForTimeout(300);
// open a zone card
await p.evaluate(()=>{const n=NT.find(x=>x.gr&&x.gr[0]==1);openNta(n)});await p.waitForTimeout(300);
console.log(await p.evaluate(()=>document.querySelector('#card').innerText.slice(0,900)));
await p.evaluate(()=>{openCong(D.cong.find(c=>c.ti=='a'))});await p.waitForTimeout(300);
console.log(await p.evaluate(()=>document.querySelector('#card').innerText.slice(0,900)));
console.log('errors after',errs);}
await b.close()})();
