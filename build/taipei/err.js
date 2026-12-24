const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();p.on('pageerror',e=>console.log(e.stack));
await p.goto(process.argv[2],{waitUntil:'load',timeout:90000});await p.waitForTimeout(3000);await b.close()})();
