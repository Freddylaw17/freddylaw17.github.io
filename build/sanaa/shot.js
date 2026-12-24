const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const [w,h,n] of [[1366,860,'d'],[390,844,'m']]){const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8765/sanaa/',{waitUntil:'load'});await p.waitForTimeout(2500);await p.screenshot({path:'/tmp/sa/'+n+'1.png'});
if(n=='d'){await p.evaluate(()=>abroad());await p.waitForTimeout(1200);await p.screenshot({path:'/tmp/sa/d2.png'});
await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.m.pop[0]>20000);openNta(n,n._l)});await p.waitForTimeout(800);await p.screenshot({path:'/tmp/sa/d3.png'});
await p.evaluate(()=>setView('find'));await p.waitForTimeout(500);await p.screenshot({path:'/tmp/sa/d4.png',fullPage:false});}
await p.close()}
await b.close()})();
