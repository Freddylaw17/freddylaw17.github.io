// Checks the Istanbul map (English at /istanbul/, Turkish at /istanbul/tr/) keeps the London legend, filter and
// usage-count behaviour, that the language button keeps the map view, and the Istanbul privacy and scope rules:
//   no phone numbers or e-mail addresses in the data, every church has a source link and a tradition,
//   every placed church lies inside Istanbul province, and neighbourhood residents add up to within 0.1% of the
//   TÜİK total for the end of 2022 (15,907,951).
// Run from the repository root:  node tests/istanbul_check.js   (needs: npm i --no-save playwright@1)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..');
const TYPES={html:'text/html; charset=utf-8',js:'text/javascript',css:'text/css',json:'application/json',png:'image/png',csv:'text/csv'};
let fails=0;const ok=(c,m)=>{console.log((c?'  ok   ':'  FAIL ')+m);if(!c)fails++};
const setSel=(p,sel,v)=>p.evaluate(([s,v])=>{const o=document.querySelector(s);o.value=v;o.dispatchEvent(new Event('change',{bubbles:true}))},[sel,v]);
const click=(p,sel)=>p.evaluate(s=>{const b=document.querySelector(s);if(!b)throw new Error('missing '+s);b.click()},sel);
const text=(p,sel)=>p.evaluate(s=>{const e=document.querySelector(s);return e?e.innerText.replace(/\s+/g,' '):''},sel);
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'content-type':TYPES[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
srv.listen(0,'127.0.0.1',async()=>{const base='http://127.0.0.1:'+srv.address().port,b=await chromium.launch();
 try{const p=await b.newPage({viewport:{width:1366,height:860}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  await p.addInitScript(()=>{try{navigator.clipboard.writeText=()=>Promise.resolve()}catch(e){}});
  await p.goto(base+'/istanbul/',{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm','gap');await setSel(p,'#wm2','pop');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pop');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','gap');await setSel(p,'#fb','Fatih');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Istanbul neighbourhood/.test(await text(p,'#card .refline')),'neighbourhood card gives the middle neighbourhood');
  ok(/Rank range/.test(await text(p,'#card')),'neighbourhood card gives the distance-gap rank range');
  const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.tn,c.a,c.w,c.note,c.src])),src:D.cong.every(c=>c.src&&c.src.length>0),
    trad:D.cong.every(c=>c.t&&c.dn),n:D.cong.length,
    box:D.cong.filter(c=>c.la!=null).every(c=>c.la>40.78&&c.la<41.62&&c.lo>27.95&&c.lo<29.98&&c.nt),
    pop:NT.reduce((s,n)=>s+(n.m.pop[0]||0),0)}));
  ok(!/(\+90|\b0)[\s-]?\(?[2-5]\d{2}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}\b|@[a-z0-9-]+\.[a-z]/i.test(d.txt),'no phone numbers or e-mail addresses in the church data');
  ok(d.src,'every church has at least one source link');
  ok(d.trad,'every church has a tradition and a denomination');
  ok(d.box,'every placed church lies inside Istanbul and in a neighbourhood');
  ok(Math.abs(d.pop-15907951)/15907951<0.001,'neighbourhood residents add up to within 0.1% of 15,907,951 (TÜİK, end of 2022)');
  await setSel(p,'#fb','');await p.fill('#q','armenian catholic');await p.waitForTimeout(1800);
  const ct=await text(p,'#count');ok(new RegExp('/ '+d.n).test(ct),'search reports a count out of all churches ('+ct+')');
  await p.evaluate(()=>openCong(D.cong[0],true));
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  await p.fill('#q','');await setSel(p,'#wm','pop');await p.waitForTimeout(600);
  const h=await p.evaluate(()=>location.hash);
  await p.click('a.uxcopy[hreflang="tr"]');await p.waitForURL(/\/istanbul\/tr\//);await p.waitForTimeout(2500);
  ok(p.url().includes('/istanbul/tr/')&&p.url().endsWith(h)&&/m=pop/.test(h),'language button opens the Turkish page with the same map view ('+h+' -> '+p.url()+')');
  ok(/Tüm \d+ kilise|\d+ \/ \d+|kilise/.test(await text(p,'#count')),'Turkish page shows the church count in Turkish');
  ok((await p.$eval('#wm',s=>s.value))==='pop','Turkish page restores the chosen colour measure');
  ok((await p.$eval('html',e=>e.lang))==='tr','Turkish page is marked lang="tr"');
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS istanbul_check');process.exit(fails?1:0)});
