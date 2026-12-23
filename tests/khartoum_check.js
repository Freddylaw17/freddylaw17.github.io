// Checks the Khartoum map keeps the London legend, filter and usage-count behaviour (same checks as parity_check.js
// for Sydney), and the Khartoum privacy and safety rules:
//   no phone numbers, e-mail addresses, street addresses or social media links in the church data,
//   no non-mainstream group listed (Jehovah's Witnesses, Latter-day Saints), no mosque wrongly labelled as a church,
//   no office, school, seminary, convent, compound, NGO, prayer group or cemetery listed as a church, no home or upper-floor gathering,
//   no unnamed church and no church outside Khartoum State, every church inside one of the 614 areas,
//   area residents add up to the WorldPop 2025 total on the home card (10,359,461), every church card says its state since the war was not checked,
//   no Church Presence Gap Index, and the page is English only (no language button).
// Run from the repository root:  node tests/khartoum_check.js   (needs: npm i --no-save playwright@1)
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
  await p.goto(base+'/khartoum/',{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  ok(!(await p.evaluate(()=>'gap' in MEAS))&&!(await p.$('#langsw')),'no Gap Index and no language button');
  await setSel(p,'#wm2','dens');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','dens');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Khartoum');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','dist');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res);openNta(n,n._l)});ok(/in the middle Khartoum area/.test(await text(p,'#card .refline')),'area card gives the middle area');
  const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.nl,c.a,c.dn,c.w,c.sub])),addr:D.cong.filter(c=>c.a).length,
    names:D.cong.map(c=>c.n+' '+(c.nl||'')).join('|'),out:D.cong.filter(c=>!c.nt).length,pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}));
  ok(!/(\+?249[\s-]?|\b0)[19]\d[\s-]?\d{3}[\s-]?\d{4}\b|[٠-٩]{7,}|@[a-z0-9-]+\.[a-z]|facebook\.com|instagram\.com|wa\.me|whatsapp/i.test(d.txt),'no phone numbers, e-mail addresses or social media links in the church data');
  ok(d.addr===0,'no street address is shown');
  ok(!/jehovah|kingdom hall|latter.day|mormon|mosque|masjid|madrasa|مسجد|خلوة|nouba|نوبة|\bopen pentecostal|christian center/i.test(d.names),'no non-mainstream group, mosque or unnamed independent group is listed');
  ok(!/office|school|seminary|convent|friary|compound|مجمع|دير|province of|church aid|prayer group|graveyard|cemetery|ministr|\bhouse\b|floor|apartment/i.test(d.names),'no office, compound, school, seminary, convent, NGO, prayer group, cemetery, ministry, house or upper floor is listed');
  ok(d.out===0,'every church is inside a Khartoum State area');
  ok(Math.abs(d.pop-10359461)<1,'area residents add up to 10,359,461 (WorldPop 2025 pre-war model, Khartoum State)');
  ok(await p.evaluate(()=>D.cong.every(c=>c.n&&!/^church$/i.test(c.n)&&c.la>15.18&&c.la<16.63&&c.lo>31.69&&c.lo<34.39)),'every church has a name and lies in Khartoum State');
  await p.evaluate(()=>openCong(D.cong[1],true));ok(/State today Not checked\. Since April 2023/.test(await text(p,'#card')),'church card says its state since April 2023 was not checked');
  ok(/not a picture of open churches/.test(await text(p,'.notice')),'top notice says the map is not a picture of open churches');
  await setSel(p,'#fb','');await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','george');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS khartoum_check');process.exit(fails?1:0)});
