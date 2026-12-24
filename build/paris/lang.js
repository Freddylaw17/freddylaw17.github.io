const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const [w,h] of [[1400,900],[390,844]]){const p=await b.newPage({viewport:{width:w,height:h}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8765/paris/');await p.waitForTimeout(1800);
await p.evaluate(()=>{const s=document.querySelector('#wm');s.value='pov';s.dispatchEvent(new Event('change'))});
await p.evaluate(()=>openCong(D.cong[5],true));await p.waitForTimeout(600);
await p.screenshot({path:`/tmp/pa/lang_${w}.png`,clip:{x:0,y:0,width:w,height:Math.min(h,200)}});
await Promise.all([p.waitForNavigation(),p.click('#uxlang')]);await p.waitForTimeout(1500);
console.log(w,p.url(),await p.evaluate(()=>[S.m,S.sel,document.documentElement.lang,document.querySelector('#uxlang').textContent]),errs);
await Promise.all([p.waitForNavigation(),p.click('#uxlang')]);await p.waitForTimeout(1200);console.log(' back',p.url())}
await b.close()})();
