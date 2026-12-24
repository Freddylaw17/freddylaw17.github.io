const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:850}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
const url=process.argv[2],out=process.argv[3];
await p.goto(url,{waitUntil:'networkidle'});await p.waitForTimeout(2500);await p.screenshot({path:out+'_map.png'});
for(const v of ['find','about']){await p.evaluate(v=>{location.hash='v='+v},v);await p.waitForTimeout(1200);await p.screenshot({path:out+'_'+v+'.png'});}
console.log('errors',JSON.stringify(errs.slice(0,8)));await b.close();})();
