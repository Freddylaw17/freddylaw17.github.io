// Checks the Sana'a map keeps the London legend and usage-count behaviour, and its safety and scope rules:
//   no church building in Sana'a is open for public worship, so no church point may stand inside Yemen (only public
//   churches of recognised churches in Eritrea, Djibouti and Oman are listed); no phone numbers or e-mail addresses;
//   every church has a source link; area residents add up to the Population Taskforce 2025 total for Sana'a City;
//   the page never offers to show private gatherings; the home card says 0.
// Run from the repository root:  node tests/sanaa_check.js   (needs: npm i --no-save playwright@1)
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
  await p.goto(base+'/sanaa/',{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','pop');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pop');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','line');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Djibouti');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  ok(/2 of 11/.test(await text(p,'#count')),'country filter keeps the two churches in Djibouti');
  await p.evaluate(()=>{const n=NT.find(x=>x.res);openNta(n,n._l)});ok(/in the middle Sana’a area/.test(await text(p,'#card .refline')),'area card gives the middle area');
  ok(/Churches here: none/.test(await text(p,'#card')),'area card says there is no church');
  const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.a,c.t,c.w,c.note,c.src])),src:D.cong.every(c=>c.src&&c.src.length>0),
    out:D.cong.every(c=>['Eritrea','Djibouti','Oman'].includes(c.b)&&(c.lo<43.5||c.lo>53)),inside:NT.length,pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}));
  ok(!/\+(?:967|291|253|968)[\s-]?\d|\b7\d{2}[\s-]?\d{3}[\s-]?\d{3}\b|@[a-z0-9-]+\.[a-z]/i.test(d.txt),'no phone numbers or e-mail addresses in the church data');
  ok(d.src,'every church has at least one source link');
  ok(d.out,'no church point inside Yemen: only public churches in Eritrea, Djibouti and Oman');
  ok(d.inside>400&&d.inside<520,'about 470 areas ('+d.inside+')');
  ok(d.pop===3849871,'area residents add up to 3,849,871 (Population Taskforce 2025, Sana\'a City)');
  const pg=fs.readFileSync(path.join(ROOT,'sanaa/index.html'),'utf8');
  ok(/Private gatherings are never shown/.test(pg)&&/Please do not send such places/.test(pg),'page says private gatherings are never shown and asks readers not to send any');
  ok(!/house church|\bunderground\b|\bconverts?\b/i.test(pg),'page has no wording on house churches, underground believers or converts');
  const home=fs.readFileSync(path.join(ROOT,'index.html'),'utf8');ok(/<h2>Sana’a<\/h2><span class="count">0 public church buildings<\/span>/.test(home),'home card counts 0 public church buildings');
  await setSel(p,'#fb','');await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','lutheran');await p.waitForTimeout(1800);
  ok(/1 of 11/.test(await text(p,'#count')),'search finds the Lutheran church in Asmara');
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS sanaa_check');process.exit(fails?1:0)});
