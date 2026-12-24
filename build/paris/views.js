const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const [u,t] of [['http://localhost:8765/paris/','fr'],['http://localhost:8765/paris/en/','en']]){
const p=await b.newPage({viewport:{width:1200,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto(u);await p.waitForTimeout(2000);
for(const v of ['find','about']){await p.click('.views button[data-v="'+v+'"]');await p.waitForTimeout(400);
 const tx=await p.evaluate(v=>document.getElementById(v=='find'?'view-find':'view-about').innerText,v);
 require('fs').writeFileSync('/tmp/pa/'+t+'_'+v+'.txt',tx);
 const bad=tx.match(/undefined|NaN|null|\[object/g);console.log(t,v,tx.length,bad);
 await p.screenshot({path:'/tmp/pa/'+t+'_'+v+'.png',fullPage:false});}
console.log(t,'errors',errs)}
await b.close()})();
