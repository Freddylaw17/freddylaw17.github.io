const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:2400}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
const url=process.argv[2],out=process.argv[3];
await p.goto(url,{waitUntil:'networkidle'});await p.waitForTimeout(2000);
for(const [v,t] of [['find',process.argv[4]||'Findings'],['about',process.argv[5]||'Method and sources']]){await p.getByRole('button',{name:t,exact:true}).first().click().catch(e=>p.getByText(t,{exact:true}).first().click());await p.waitForTimeout(1200);await p.screenshot({path:out+'_'+v+'.png'});}
console.log('errors',JSON.stringify(errs.slice(0,8)));await b.close();})();
