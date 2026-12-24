const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const [u,tag] of [['http://localhost:8765/warsaw/','en'],['http://localhost:8765/warsaw/pl/','pl']]){
const p=await b.newPage({viewport:{width:1400,height:900}});
p.on('pageerror',e=>console.log(tag,'ERR',e.message));p.on('console',m=>{if(m.type()=='error')console.log(tag,'CONSOLE',m.text())});
await p.goto(u,{waitUntil:'networkidle'});await p.waitForTimeout(2000);
await p.screenshot({path:'/tmp/wa/shot_'+tag+'.png'});
await p.selectOption('#wm','gap').catch(e=>console.log('wm',e.message));await p.waitForTimeout(800);
await p.screenshot({path:'/tmp/wa/shot_'+tag+'_gap.png'});
// click first area via openNta
await p.evaluate(()=>{const n=D.nta.features[5].properties; if(typeof openNta=='function') openNta(n)});await p.waitForTimeout(500);
await p.screenshot({path:'/tmp/wa/shot_'+tag+'_area.png'});
await p.evaluate(()=>{if(typeof openCong=='function') openCong(D.cong[0])});await p.waitForTimeout(500);
await p.screenshot({path:'/tmp/wa/shot_'+tag+'_church.png'});
await p.click('button[data-v="find"]');await p.waitForTimeout(800);
await p.screenshot({path:'/tmp/wa/shot_'+tag+'_find.png',fullPage:false});
const ft=await p.evaluate(()=>document.querySelector('#view-find, .find, main')?document.body.innerText.slice(0,200):'');
await p.click('button[data-v="about"]');await p.waitForTimeout(800);
await p.screenshot({path:'/tmp/wa/shot_'+tag+'_about.png'});
await p.click('button[data-v="table"]');await p.waitForTimeout(800);
await p.screenshot({path:'/tmp/wa/shot_'+tag+'_table.png'});
await p.close();}
await b.close();})();
