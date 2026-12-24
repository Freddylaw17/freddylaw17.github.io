const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const errs=[];
for(const [w,h,nm] of [[1400,900,'fr_desk'],[390,844,'fr_phone']]){const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>errs.push(nm+': '+e.message));
await p.goto('http://localhost:8765/niamey/fr/#m=gap&c=NIA07');await p.waitForTimeout(2500);await p.screenshot({path:'/tmp/nia/'+nm+'.png'});
if(nm=='fr_desk'){await p.click('button[data-v="find"]');await p.waitForTimeout(800);await p.screenshot({path:'/tmp/nia/fr_find.png',fullPage:true});
await p.click('button[data-v="about"]');await p.waitForTimeout(500);await p.screenshot({path:'/tmp/nia/fr_about.png',fullPage:true});
await p.click('button[data-v="map"]');const href=await p.$eval('#langsw',a=>a.href);console.log('switch',href);
await p.evaluate(()=>{const n=NT.find(n=>n.n=='Koubia');openNta(n,n._l)});await p.waitForTimeout(700);await p.screenshot({path:'/tmp/nia/fr_nta.png'})}
await p.close()}
console.log(errs.join('\n')||'no errors');await b.close()})();
