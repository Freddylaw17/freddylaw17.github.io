// Checks the Jerusalem map keeps the London legend, filter and usage-count behaviour (same checks as parity_check.js
// for Sydney), and the Jerusalem privacy and scope rules:
//   no phone numbers, e-mail addresses or social media links in the church data, no flat or room address shown,
//   no non-mainstream group listed (Jehovah's Witnesses, Latter-day Saints) and no mosque or synagogue wrongly labelled as a church,
//   every church inside one of the census areas, census-area residents add up to the CBS 2022 total on the home card (1,005,940),
//   and no Church Presence Gap Index (on purpose: in Jerusalem it would in effect rank Jewish and Muslim neighbourhoods).
// The Arabic page /jerusalem/ar/ and Hebrew page /jerusalem/he/ must load without errors, say lang="ar"/"he" dir="rtl",
// and the language buttons keep the view.
// Run from the repository root:  node tests/jerusalem_check.js   (needs: npm i --no-save playwright@1)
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
  await p.goto(base+'/jerusalem/',{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','wage');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','wage');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Quarter 25 (Old City)');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','wage');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res);openNta(n,n._l)});ok(/in the middle Jerusalem census area/.test(await text(p,'#card .refline')),'census-area card gives the middle census area');
  ok(/Majority religion of residents/.test(await text(p,'#card')),'census-area card gives the majority religion');
  ok(await p.evaluate(()=>D.gap.n===0&&![...document.querySelectorAll('#wm option')].some(o=>/gap/i.test(o.value))),'no Church Presence Gap Index (on purpose)');
  const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w,c.sub])),flat:D.cong.some(c=>/\b(floor|room|flat|apartment|suite)\b|שקה|דירה|קומה|شقة|الطابق/i.test(c.a)),
    names:D.cong.map(c=>c.n+' '+(c.nl||'')+' '+(c.nh||'')+' '+c.dn).join('|'),out:D.cong.filter(c=>!c.nt).length,pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}));
  ok(!/(\+?972[\s-]?|\b0)(5\d|[2-9])[\s-]?\d{3}[\s-]?\d{4}\b|\+970|[٠-٩]{7,}|@[a-z0-9-]+\.[a-z]|facebook\.com|instagram\.com|wa\.me|whatsapp/i.test(d.txt),'no phone numbers, e-mail addresses or social media links in the church data');
  ok(!d.flat,'no flat or room address is shown');
  ok(!/jehovah|kingdom hall|latter.day|mormon|brigham|شهود يهوه|المورمون|עדי יהוה|מורמונים|mosque|masjid|مسجد|جامع|synagogue|בית כנסת|كنيس(?!ة)/i.test(d.names),'no non-mainstream group, mosque or shrine is listed');
  ok(d.out===0,'every church is inside a Jerusalem census area');
  ok(Math.abs(d.pop-1005940)<1,'census-area residents add up to 1,005,940 (CBS Census 2022, Jerusalem)');
  await setSel(p,'#fb','');await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','sepulchre');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));
  await p.goto(base+'/jerusalem/#m=pop',{waitUntil:'load'});await p.waitForTimeout(1500);
  for(const L of ['ar','he'])ok(await p.evaluate(L=>{const a=document.querySelector('#langsw a[hreflang="'+L+'"]');a.onclick();return new RegExp('/jerusalem/'+L+'/#m=pop$').test(a.href)},L),'the '+L+' button keeps the map view');
  for(const [L,re,other] of [['ar',/[\u0600-\u06ff]/,'he'],['he',/[\u0590-\u05ff]/,'ar']]){
   const q=await b.newPage({viewport:{width:1366,height:860}});const e2=[];q.on('pageerror',e=>e2.push(e.message));
   await q.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
   await q.goto(base+'/jerusalem/'+L+'/#m=pop',{waitUntil:'load'});await q.waitForTimeout(2500);
   ok((await q.evaluate(()=>document.documentElement.lang+' '+document.documentElement.dir))===L+' rtl','the '+L+' page says lang="'+L+'" dir="rtl"');
   ok(await q.evaluate(()=>{const a=document.querySelector('#langsw a[hreflang="en"]');a.onclick();return /\/jerusalem\/#m=pop$/.test(a.href)}),'the English button on the '+L+' page keeps the map view');
   ok(await q.evaluate(o=>{const a=document.querySelector('#langsw a[hreflang="'+o+'"]');a.onclick();return new RegExp('/jerusalem/'+o+'/#m=pop$').test(a.href)},other),'the '+other+' button on the '+L+' page keeps the map view');
   const nm=await q.evaluate(()=>[NT.filter(n=>n.res).every(n=>n.n)&&NT[0].n,D.cong.filter(c=>!/[\u0590-\u06ff]/.test(c.n)).length,document.getElementById('findIn')?1:0]);
   ok(re.test(nm[0])&&nm[1]===0,'the '+L+' page shows area and church names in its own script');
   await q.click('[data-v="find"]');await q.waitForTimeout(500);ok(re.test(await text(q,'#findIn h2')),'the '+L+' findings are translated');
   ok(!e2.length,'no JavaScript error on the '+L+' page'+(e2.length?': '+e2[0]:''));await q.close()}
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS jerusalem_check');process.exit(fails?1:0)});
