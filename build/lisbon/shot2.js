const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:2400}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto(process.argv[2],{waitUntil:'networkidle'});await p.waitForTimeout(2000);
for(const [t,f] of [['Findings','find'],['Method and sources','about']]){await p.getByRole('button',{name:t,exact:true}).first().click().catch(async()=>{await p.getByText(t,{exact:true}).first().click()});await p.waitForTimeout(1200);await p.screenshot({path:process.argv[3]+'_'+f+'.png'});}
console.log('errors',JSON.stringify(errs));await b.close();})();
