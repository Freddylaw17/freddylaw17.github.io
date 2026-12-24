const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const errs=[];
for(const [w,h,nm] of [[1400,900,'desk'],[390,844,'phone']]){const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>errs.push(nm+': '+e.message));p.on('console',m=>{if(m.type()=='error')errs.push(nm+' console: '+m.text())});
await p.goto('http://localhost:8765/algiers/');await p.waitForTimeout(2500);await p.screenshot({path:'/tmp/alg/'+nm+'.png'});
if(nm=='desk'){await p.evaluate(()=>{const c=D.cong[0];openCong(c,false)});await p.waitForTimeout(800);await p.screenshot({path:'/tmp/alg/desk_card.png'});
await p.click('button[data-v="find"]');await p.waitForTimeout(800);await p.screenshot({path:'/tmp/alg/find.png',fullPage:true});
await p.click('button[data-v="about"]');await p.waitForTimeout(500);await p.screenshot({path:'/tmp/alg/about.png',fullPage:true});
await p.click('button[data-v="map"]');await p.evaluate(()=>{const n=NT.find(n=>n.n=='Reghaïa');openNta(n,ntaLayer.getLayers().find(l=>l.feature.properties.n=='Reghaïa'))});await p.waitForTimeout(700);await p.screenshot({path:'/tmp/alg/desk_nta.png'})}
await p.close()}
console.log(errs.join('\n')||'no errors');await b.close()})();
