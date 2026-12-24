const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8765/havana/#findings',{waitUntil:'networkidle'});await p.waitForTimeout(1500);
const tabs=await p.$$eval('nav button, nav a, [role=tab]',e=>e.map(x=>x.textContent.trim()+'|'+(x.dataset.go||x.getAttribute('href')||'')));console.log(tabs.slice(0,12));
await p.click('text=Findings');await p.waitForTimeout(1000);
console.log((await p.evaluate(()=>document.querySelector('#findIn').innerText)).slice(0,5000));
await p.click('text=Method and sources');await p.waitForTimeout(800);
console.log((await p.evaluate(()=>document.querySelector('#aboutIn').innerText)).slice(0,600));console.log('errs',errs);await b.close();})();
