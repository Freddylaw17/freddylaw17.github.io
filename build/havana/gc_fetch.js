const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
for(const u of process.argv.slice(2)){await p.goto(u,{waitUntil:'domcontentloaded',timeout:60000});await p.waitForTimeout(6000);
const h=await p.content();require('fs').writeFileSync('/tmp/hv/raw/'+u.replace(/[^a-z0-9]+/gi,'_')+'.html',h);console.log(u,h.length,(await p.title()));}
await b.close();})();
