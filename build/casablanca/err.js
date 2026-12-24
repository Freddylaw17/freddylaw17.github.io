const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();const e=[];p.on('pageerror',x=>e.push(x.message));p.on('console',m=>{if(m.type()=='error')e.push(m.text())});
await p.goto(process.argv[2],{waitUntil:'networkidle'});await p.waitForTimeout(2000);console.log(JSON.stringify(e));await b.close()})();
