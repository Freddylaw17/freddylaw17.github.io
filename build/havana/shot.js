const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const [u,f] of [['/havana/','en'],['/havana/es/','es']]){const p=await b.newPage({viewport:{width:1400,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
await p.goto('http://localhost:8765'+u,{waitUntil:'networkidle'});await p.waitForTimeout(2500);await p.screenshot({path:'/tmp/hv/site/'+f+'.png'});
for(const t of ['find','about','list']){const el=await p.$('[data-go="'+t+'"]');if(el){await el.click().catch(()=>{});await p.waitForTimeout(800);await p.screenshot({path:'/tmp/hv/site/'+f+'_'+t+'.png',fullPage:false});}}
console.log(u,'errors',JSON.stringify(errs.slice(0,5)));
console.log((await p.evaluate(()=>document.body.innerText)).slice(0,600).replace(/\n+/g,' | '));}
await b.close();})();
