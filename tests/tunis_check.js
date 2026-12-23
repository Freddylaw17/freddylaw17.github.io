// Checks the Tunis map keeps the London legend, filter and usage-count behaviour (same checks as parity_check.js
// for Singapore), and the Tunis privacy and scope rules:
//   no phone numbers or e-mail addresses in the data, every church has at least two source links,
//   only the hand-checked, officially open church buildings are shown (never a former church, a private gathering or
//   a house church), only the allowed church families are used, no service times are shown,
//   and area residents add up to the WorldPop 2025 total. The French page /tunis/fr/ gets the same checks.
// Run from the repository root:  node tests/tunis_check.js   (needs: npm i --no-save playwright@1)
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
  await p.goto(base+'/tunis/',{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','men');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','men');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','road');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Mohamedia');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Tunis area/.test(await text(p,'#card .refline')),'area card gives the middle area');
  ok(/Rank range/.test(await text(p,'#card')),'area card gives the distance-gap rank range');
  const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.a,c.t,c.w,c.note,c.src])),src:D.cong.every(c=>c.src&&c.src.length>1),fams:[...new Set(D.cong.map(c=>c.g))].sort().join(''),
    ok:D.cong.map(c=>c.id+'@'+c.la.toFixed(3)+','+c.lo.toFixed(3)).sort().join(' '),
    pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}));
  ok(!/\+?216[\s-]?\d|\b0\d[\s-]?\d{3}[\s-]?\d{4}\b|@[a-z0-9-]+\.[a-z]/i.test(d.txt),'no phone numbers or e-mail addresses in the church data');
  ok(d.src,'every church has at least two source links');
  ok(d.ok==='TUN01@36.800,10.179 TUN02@36.819,10.181 TUN03@36.816,10.302 TUN04@36.876,10.339 TUN05@36.803,10.174 TUN06@36.796,10.178 TUN07@36.801,10.179 TUN08@36.802,10.186','only the eight hand-checked, officially open church buildings are shown (a new church needs a source check and an update here)');
  ok(/^[ACOP]+$/.test(d.fams),'only Catholic, Anglican, Reformed and Orthodox churches are shown');
  ok(!/\b\d{1,2}\s?(h|:)\s?\d{2}\b|\b\d{1,2}\s?(am|pm)\b/i.test(d.txt),'no service times in the church data');
  ok(!/house church|home group|convert|acropolium|aouina|m[ée]grine|maxula|zmerli/i.test(d.txt),'no private gatherings or former churches in the church data');
  ok(Math.abs(d.pop-2995866)<10,'area residents add up to 2,995,866 (WorldPop 2025)');
  await setSel(p,'#fb','');await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','anglican');await p.waitForTimeout(1800);
  ok(/1 of 8/.test(await text(p,'#count')),'search finds the Anglican church');
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));
  // French page /tunis/fr/: same safety rules, French text, and a language button that keeps the map view
  const f=await b.newPage({viewport:{width:1366,height:860}});const ferrs=[];f.on('pageerror',e=>ferrs.push(e.message));
  await f.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  await f.goto(base+'/tunis/fr/',{waitUntil:'load'});await f.waitForTimeout(2500);
  ok((await f.$eval('html',h=>h.lang))==='fr','French page has lang="fr"');
  const fd=await f.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.a,c.t,c.w,c.note,c.src])),fams:[...new Set(D.cong.map(c=>c.g))].sort().join(''),
    ok:D.cong.map(c=>c.id+'@'+c.la.toFixed(3)+','+c.lo.toFixed(3)).sort().join(' '),pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}));
  ok(fd.ok===d.ok,'French page shows exactly the same eight church buildings');
  ok(/^[ACOP]+$/.test(fd.fams),'French page: only Catholic, Anglican, Reformed and Orthodox churches');
  ok(!/\+?216[\s-]?\d|\b0\d[\s-]?\d{3}[\s-]?\d{4}\b|@[a-z0-9-]+\.[a-z]/i.test(fd.txt),'French page: no phone numbers or e-mail addresses');
  ok(!/\b\d{1,2}\s?(h|:)\s?\d{2}\b|\b\d{1,2}\s?(am|pm)\b/i.test(fd.txt),'French page: no service times');
  ok(!/house church|home group|convert|maison|[ée]glise de maison|acropolium|aouina|m[ée]grine|maxula|zmerli/i.test(fd.txt),'French page: no private gatherings or former churches');
  ok(Math.abs(fd.pop-2995866)<10,'French page: area residents add up to 2,995,866');
  ok(/Liste complète des églises/.test(await f.content()),'French page text is in French');
  await f.evaluate(()=>openCong(D.cong[1],true));await f.waitForTimeout(600);const fh=await f.evaluate(()=>location.hash);
  const lh=await f.evaluate(()=>{const a=document.getElementById('langsw');a.onclick.call(a);return a.getAttribute('href')});
  ok(fh.length>1&&lh==='../'+fh,'language button to English keeps the map view ('+lh+')');
  const eh=await p.evaluate(()=>{const a=document.getElementById('langsw');a.onclick.call(a);return a.getAttribute('href')});
  ok(/^fr\/#./.test(eh)&&eh.slice(3)===(await p.evaluate(()=>location.hash)),'language button to French keeps the map view ('+eh+')');
  ok(!ferrs.length,'French page: no JavaScript error'+(ferrs.length?': '+ferrs[0]:''));
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS tunis_check');process.exit(fails?1:0)});
