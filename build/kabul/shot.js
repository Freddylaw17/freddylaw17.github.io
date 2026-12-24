const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const errs=[];
for(const [w,h,n] of [[1400,900,'desk'],[390,844,'phone']]){
 const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>errs.push(n+': '+e.message));p.on('console',m=>{if(m.type()=='error')errs.push(n+' console: '+m.text())});
 await p.goto('http://localhost:8765/kabul/',{waitUntil:'load'});await p.waitForTimeout(2500);await p.screenshot({path:'/tmp/kb/'+n+'.png'});
 if(n=='desk'){await p.click('button[data-v="find"]');await p.waitForTimeout(500);await p.screenshot({path:'/tmp/kb/find.png',fullPage:true});
  await p.click('button[data-v="map"]');await p.click('#babroad');await p.waitForTimeout(1500);await p.screenshot({path:'/tmp/kb/abroad.png'});
  await p.goto('http://localhost:8765/kabul/#m=pop',{waitUntil:'load'});await p.waitForTimeout(2000);await p.mouse.click(760,450);await p.waitForTimeout(800);await p.screenshot({path:'/tmp/kb/pop.png'});}
}
console.log(errs.join('\n')||'no errors');await b.close()})();
