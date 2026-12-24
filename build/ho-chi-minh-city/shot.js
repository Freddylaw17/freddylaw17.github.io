const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1366,height:860}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://127.0.0.1:8765/ho-chi-minh-city/',{waitUntil:'load'});await p.waitForTimeout(3500);
await p.screenshot({path:'/tmp/hcm/s_map.png'});
for(const v of ['find','about','list']){await p.evaluate(v=>{const b=document.querySelector('[data-go="'+v+'"],[data-v="'+v+'"]');if(b)b.click()},v);await p.waitForTimeout(1200);await p.screenshot({path:'/tmp/hcm/s_'+v+'.png',fullPage:false});}
const ph=await b.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});await ph.goto('http://127.0.0.1:8765/ho-chi-minh-city/',{waitUntil:'load'});await ph.waitForTimeout(3000);await ph.screenshot({path:'/tmp/hcm/s_phone.png'});
console.log(errs);await b.close()})();
