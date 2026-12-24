const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:900}});const errs=[];
p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('console',m=>{if(m.type()=='error')errs.push('CONSOLE '+m.text())});
const u=process.argv[2];await p.goto(u,{waitUntil:'networkidle',timeout:90000});await p.waitForTimeout(3000);
await p.screenshot({path:process.argv[3]});
for(const v of (process.argv[4]||'').split(',').filter(Boolean)){await p.evaluate(v=>{location.hash='v='+v},v);await p.waitForTimeout(1500);await p.screenshot({path:process.argv[3].replace('.png','_'+v+'.png'),fullPage:false});}
console.log(errs.slice(0,10).join('\n')||'no errors');await b.close()})();
