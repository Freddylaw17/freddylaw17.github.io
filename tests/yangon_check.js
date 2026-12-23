// Checks the Yangon map keeps the London legend, filter and usage-count behaviour (same checks as parity_check.js
// for Sydney), and the Yangon privacy and safety rules:
//   no phone numbers, e-mail addresses, street addresses or social media links in the church data,
//   no non-mainstream group listed (Jehovah's Witnesses, Latter-day Saints, Iglesia ni Cristo, United Pentecostal, True Jesus Church),
//   no pagoda, monastery or temple wrongly labelled as a church, no house church, office, school, seminary or ministry listed as a church,
//   every church inside one of the 655 wards and remainders, residents add up to the 2023 projection on the home card (6,403,809),
//   and every church has a family from an established denomination (no "denomination not found"),
//   no Church Presence Gap Index, and the page is English only (no language button).
// Run from the repository root:  node tests/yangon_check.js   (needs: npm i --no-save playwright@1)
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
  await p.goto(base+'/yangon/',{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  ok(!(await p.evaluate(()=>'gap' in MEAS))&&!(await p.$('#langsw')),'no Gap Index and no language button');
  await setSel(p,'#wm2','grow');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','grow');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Insein');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','grow');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says ward colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res);openNta(n,n._l)});ok(/in the middle Yangon ward/.test(await text(p,'#card .refline')),'ward card gives the middle ward');
  const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.nl,c.a,c.dn,c.w,c.sub])),addr:D.cong.filter(c=>c.a).length,
    names:D.cong.map(c=>c.n+' '+(c.nl||'')).join('|'),out:D.cong.filter(c=>!c.nt).length,pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}));
  ok(!/(\+?95[\s-]?|\b0)9[\s-]?\d{3}[\s-]?\d{3,4}[\s-]?\d{2,4}\b|\b0?1[\s-]?\d{6,7}\b|[၀-၉]{6,}|@[a-z0-9-]+\.[a-z]|facebook\.com|fb\.me|instagram\.com|youtube|youtu\.be|viber|wa\.me|whatsapp/i.test(d.txt),'no phone numbers, e-mail addresses or social media links in the church data');
  ok(d.addr===0,'no street address is shown');
  ok(!/jehovah|kingdom hall|latter.day|mormon|iglesia ni cristo|united pentecostal|true jesus|pagoda|monastery|temple|mosque|dargah|ဘုန်းကြီးကျောင်း|စေတီ|ဓမ္မာရုံ|ဘုရားကြီး/i.test(d.names),'no non-mainstream group, pagoda, monastery, temple or mosque is listed');
  ok(!/house church|home church|\bhome\b/i.test(d.names),'no house church or home gathering is listed');
  ok(await p.evaluate(()=>D.cong.every(c=>c.g&&c.g!='I'&&c.dn)),'every church has a family and a church body or "not stated"');
  ok(!/(ship){2}|Karachi|union council/i.test(await p.content()),'no leftover template words or doubled "ship"');
  ok(!/office|school|seminary(?! hill)|institute|college|convention|conference|youth|fellowship$|bible society|ministr|mission cent|floor/i.test(d.names),'no office, convention, school, seminary, youth group, ministry or upper floor is listed');
  ok(d.out===0,'every church is inside a Yangon ward');
  ok(Math.abs(d.pop-6403809)<1,'ward residents add up to 6,403,809 (2023 projection, 33 townships)');
  await setSel(p,'#fb','');await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','george');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS yangon_check');process.exit(fails?1:0)});
