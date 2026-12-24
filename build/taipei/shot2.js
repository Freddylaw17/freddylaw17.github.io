const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:1000}});const errs=[];
p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('console',m=>{if(m.type()=='error')errs.push('CONSOLE '+m.text())});
await p.goto(process.argv[2],{waitUntil:'networkidle',timeout:90000});await p.waitForTimeout(2000);
const vs=await p.$$eval('nav.views button',bs=>bs.map(b=>b.dataset.v));console.log(vs);
for(const v of vs.slice(1)){await p.click('nav.views button[data-v="'+v+'"]');await p.waitForTimeout(1200);await p.screenshot({path:process.argv[3]+'_'+v+'.png',fullPage:true});
 const t=await p.evaluate(()=>document.querySelector('.views ~ *')?'':'');}
// open a church card
await p.click('nav.views button[data-v="'+vs[0]+'"]');await p.waitForTimeout(800);
await p.click('#list li button, .list button, .clist button').catch(()=>{});await p.waitForTimeout(1500);await p.screenshot({path:process.argv[3]+'_card.png'});
console.log(errs.slice(0,10).join('\n')||'no errors');await b.close()})();
