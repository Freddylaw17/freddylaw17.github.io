const {chromium,devices}=require('playwright');
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();
await p.goto('http://127.0.0.1:8765/ho-chi-minh-city/',{waitUntil:'load'});await p.waitForTimeout(3000);
await p.screenshot({path:'/tmp/hcm/s_phone.png'});
await p.click('button[data-v="find"]');await p.waitForTimeout(1000);await p.screenshot({path:'/tmp/hcm/s_phone_find.png'});
await b.close()})();
