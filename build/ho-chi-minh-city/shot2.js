const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1366,height:860}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://127.0.0.1:8765/ho-chi-minh-city/',{waitUntil:'load'});await p.waitForTimeout(3000);
for(const v of ['find','about']){await p.click('button[data-v="'+v+'"]');await p.waitForTimeout(1200);
 const t=await p.evaluate(v=>document.querySelector(v=='find'?'#findIn':'#aboutIn').innerText,v);require('fs').writeFileSync('/tmp/hcm/'+v+'.txt',t);
 await p.screenshot({path:'/tmp/hcm/s_'+v+'.png'});}
console.log(errs);await b.close()})();
