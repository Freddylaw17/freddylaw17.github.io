// Checks the Niamey map keeps the London legend, filter and usage-count behaviour (same checks as parity_check.js
// for Singapore), and the Niamey privacy and scope rules:
//   no phone numbers or e-mail addresses in the data, every church has a source link and a church family,
//   only the hand-checked, publicly listed church buildings are shown (never a private gathering),
//   and area residents add up to the WorldPop 2025 total.
// Run from the repository root:  node tests/niamey_check.js   (needs: npm i --no-save playwright@1)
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
  await p.goto(base+'/niamey/',{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','men');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','men');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','road');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Niamey IV');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Niamey area/.test(await text(p,'#card .refline')),'area card gives the middle area');
  ok(/Rank range/.test(await text(p,'#card')),'area card gives the distance-gap rank range');
  const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.a,c.t,c.w,c.note,c.src])),src:D.cong.every(c=>c.src&&c.src.length>0&&c.fm),
    ok:D.cong.map(c=>c.id+'@'+c.la.toFixed(3)+','+c.lo.toFixed(3)).sort().join(' '),
    pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}));
  ok(!/\+?227[\s-]?\d|\b0\d[\s-]?\d{3}[\s-]?\d{4}\b|@[a-z0-9-]+\.[a-z]/i.test(d.txt),'no phone numbers or e-mail addresses in the church data');
  ok(d.src,'every church has a source link and a church family');
  ok(d.ok==='NIA01@13.518,2.111 NIA02@13.519,2.145 NIA03@13.551,2.087 NIA04@13.534,2.083 NIA05@13.489,2.101 NIA06@13.550,2.120 NIA07@13.469,2.184 NIA08@13.470,2.139 NIA09@13.572,2.106 NIA10@13.533,2.123 NIA11@13.511,2.121 NIA12@13.486,2.096 NIA13@13.524,2.069 NIA14@13.514,2.096 NIA15@13.508,2.114 NIA16@13.526,2.120 NIA17@13.526,2.129 NIA18@13.544,2.127 NIA19@13.457,2.149 NIA20@13.481,2.099 NIA21@13.529,2.078 NIA22@13.491,2.094 NIA23@13.543,2.097','only the hand-checked, publicly listed church buildings are shown (a new church needs a source check and an update here)');
  ok(Math.abs(d.pop-1581430)<10,'area residents add up to 1,581,430 (WorldPop 2025)');
  await setSel(p,'#fb','');await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','adventist');await p.waitForTimeout(1800);
  ok(/1 of 23/.test(await text(p,'#count')),'search finds the Adventist church');
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS niamey_check');process.exit(fails?1:0)});
