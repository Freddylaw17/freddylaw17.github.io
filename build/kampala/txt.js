const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8765/nairobi/sw/',{waitUntil:'domcontentloaded'});await p.waitForTimeout(2500);
let out=await p.evaluate(()=>document.body.innerText);
for(const v of ['find','about','table']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(800);out+='\n=====\n'+await p.evaluate(()=>document.body.innerText);}
require('fs').writeFileSync('/tmp/kp/sw_text.txt',out);console.log('errs',errs);await b.close()})();
