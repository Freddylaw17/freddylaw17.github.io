const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:900}});
const errs=[];p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
await p.goto('http://localhost:8765/mumbai/',{waitUntil:'networkidle'});await p.waitForTimeout(1500);
await p.screenshot({path:'/tmp/mum/s_map.png'});
await p.click('button[data-v="find"]');await p.waitForTimeout(500);await p.screenshot({path:'/tmp/mum/s_find.png',fullPage:false});
const ft=await p.$eval('#findIn',e=>e.innerText.slice(0,3000));console.log(ft);
await p.click('button[data-v="about"]');await p.waitForTimeout(300);
await p.click('button[data-v="map"]');await p.waitForTimeout(300);
await p.click('.uxtab[data-p="c"]');const first=await p.$('#list [data-c]');if(first){await first.click();await p.waitForTimeout(800);console.log('CARD',(await p.$eval('#card',e=>e.innerText)).slice(0,900));await p.screenshot({path:'/tmp/mum/s_card.png'})}
await p.goto('http://localhost:8765/mumbai/#m=slum&ly=sa',{waitUntil:'networkidle'});await p.waitForTimeout(1200);await p.mouse.click(700,450);await p.waitForTimeout(800);console.log('AREA',(await p.$eval('#card',e=>e.innerText)).slice(0,900));await p.screenshot({path:'/tmp/mum/s_area.png'});
console.log('ERRS',errs);await b.close()})();
