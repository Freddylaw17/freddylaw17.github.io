const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const [u,vp] of [['/geneva/',{width:1400,height:900}],['/geneva/fr/',{width:1400,height:900}],['/geneva/',{width:390,height:844}]]){
 const p=await b.newPage({viewport:vp});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
 await p.goto('http://localhost:8765'+u);await p.waitForTimeout(2500);
 const tag=u.replace(/\//g,'_')+vp.width;
 await p.screenshot({path:'/tmp/gva/shot'+tag+'.png'});
 const info=await p.evaluate(()=>({n:document.querySelectorAll('#list [role=listitem], #list button').length,count:document.querySelector('#count')?.textContent,wm:[...document.querySelectorAll('#wm option')].map(o=>o.textContent).join(' | '),leg:document.querySelector('#wlegend')?.innerText.slice(0,300)}));
 console.log(u,vp.width,JSON.stringify(info));
 if(vp.width>1000){
  await p.evaluate(()=>{const n=NT.find(x=>x.n=='Saint-Genis-Pouilly');openNta? 0:0});
  for(const v of ['find','about','table']){await p.click('button[data-v='+v+']');await p.waitForTimeout(800);await p.screenshot({path:'/tmp/gva/shot'+tag+v+'.png',fullPage:false});}
  const t=await p.evaluate(()=>document.querySelector('#findIn').innerText.slice(0,1500));console.log(t);
  await p.click('button[data-v=map]');await p.waitForTimeout(500);
  await p.click('#list button');await p.waitForTimeout(800);console.log('CARD',await p.evaluate(()=>document.querySelector('#card').innerText.slice(0,900)));
  await p.screenshot({path:'/tmp/gva/shot'+tag+'card.png'});
  await p.mouse.click(700,450);await p.waitForTimeout(800);console.log('CARD2',await p.evaluate(()=>document.querySelector('#card').innerText.slice(0,900)));
  await p.screenshot({path:'/tmp/gva/shot'+tag+'card2.png'});
  console.log('LANG',await p.evaluate(()=>document.querySelector('#langsw').href));
 }
 console.log('ERRORS',errs);await p.close()}
await b.close()})();
