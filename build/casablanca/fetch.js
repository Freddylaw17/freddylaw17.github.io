const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
for(const u of process.argv.slice(2)){try{await p.goto(u,{timeout:60000,waitUntil:'domcontentloaded'});await p.waitForTimeout(4000);
const t=await p.evaluate(()=>document.body.innerText);const L=await p.evaluate(()=>[...document.querySelectorAll('a')].map(a=>a.href).filter(h=>/paroiss|diocese-alger|lieu|eglise/i.test(h)));
console.log('=== '+u+'\n'+t.slice(0,15000)+'\nLINKS '+[...new Set(L)].join('\n'));}catch(e){console.log('ERR',u,e.message)}}
await b.close()})();
