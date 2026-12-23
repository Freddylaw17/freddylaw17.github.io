// Checks the Cairo map keeps the London legend, filter and usage-count behaviour (same checks as parity_check.js
// for Sydney), and the Cairo privacy and scope rules:
//   no phone numbers, e-mail addresses or social media links in the church data, no flat or room address shown,
//   no non-mainstream group listed (Jehovah's Witnesses, Latter-day Saints) and no mosque or shrine wrongly labelled as a church,
//   every church inside one of the 445 shiakhas, and shiakha residents add up to the WorldPop 2025 total on the home card (20,243,306).
// The Arabic page /cairo/ar/ must load without errors, say lang="ar" dir="rtl", and both language buttons keep the view.
// Run from the repository root:  node tests/cairo_check.js   (needs: npm i --no-save playwright@1)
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
  await p.goto(base+'/cairo/',{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','rwi');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','rwi');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Shubra');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','rwi');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says shiakha colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Cairo shiakha/.test(await text(p,'#card .refline')),'shiakha card gives the middle shiakha');
  ok(/Rank range/.test(await text(p,'#card')),'shiakha card gives the Gap Index rank range');
  const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w,c.sub])),flat:D.cong.some(c=>/\b(floor|room|flat|apartment|suite|tower)\b|شقة|شقه|الدور|عمارة|عماره|برج/i.test(c.a)),
    names:D.cong.map(c=>c.n+' '+(c.nl||'')).join('|'),out:D.cong.filter(c=>!c.nt).length,pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}));
  ok(!/(\+?20[\s-]?|\b0)1[0125][\s-]?\d{3,4}[\s-]?\d{4}\b|\b0?2[\s-]?\d{4}[\s-]?\d{4}\b|[٠-٩]{7,}|@[a-z0-9-]+\.[a-z]|facebook\.com|instagram\.com|wa\.me|whatsapp/i.test(d.txt),'no phone numbers, e-mail addresses or social media links in the church data');
  ok(!d.flat,'no flat or room address is shown');
  ok(!/jehovah|kingdom hall|latter.day|mormon|شهود يهوه|المورمون|mosque|masjid|مسجد|جامع|زاوية|ضريح|مقام/i.test(d.names),'no non-mainstream group, mosque or shrine is listed');
  ok(d.out===0,'every church is inside a Greater Cairo shiakha');
  ok(Math.abs(d.pop-20243306)<1,'shiakha residents add up to 20,243,306 (WorldPop 2025, Greater Cairo)');
  await setSel(p,'#fb','');await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','george');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));
  await p.goto(base+'/cairo/#m=pop',{waitUntil:'load'});await p.waitForTimeout(1500);
  ok(await p.evaluate(()=>{const a=document.getElementById('langsw');a.onclick();return /\/cairo\/ar\/#m=pop$/.test(a.href)}),'the Arabic button keeps the map view');
  const q=await b.newPage({viewport:{width:1366,height:860}});const e2=[];q.on('pageerror',e=>e2.push(e.message));
  await q.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  await q.goto(base+'/cairo/ar/#m=pop',{waitUntil:'load'});await q.waitForTimeout(2500);
  ok((await q.evaluate(()=>document.documentElement.lang+' '+document.documentElement.dir))==='ar rtl','the Arabic page says lang="ar" dir="rtl"');
  ok(await q.evaluate(()=>{const a=document.getElementById('langsw');a.onclick();return /\/cairo\/#m=pop$/.test(a.href)}),'the English button keeps the map view');
  ok(await q.evaluate(()=>D.cong.length>0)&&/[\u0600-\u06ff]/.test(await q.evaluate(()=>NT[0].n)),'Arabic page shows shiakha names in Arabic');
  ok(!e2.length,'no JavaScript error on the Arabic page'+(e2.length?': '+e2[0]:''));
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS cairo_check');process.exit(fails?1:0)});
