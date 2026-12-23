// Checks the Phnom Penh map keeps the London legend, filter and usage-count behaviour (same checks as parity_check.js),
// and the Phnom Penh privacy and scope rules:
//   no phone numbers, e-mail addresses or social media links in the church data, no listing address shown,
//   no non-mainstream group listed (Latter-day Saints, Jehovah's Witnesses, New Apostolic, True Jesus, Good News Mission, Branham,
//   Oneness), no pagoda, mosque, shrine, shop, office, school or ministry listed as a church, no home gathering,
//   every church inside one of the 105 sangkats, residents add up to the NIS 2024 projection (2,543,729), Findings and Method fill in,
//   and the page is English only (no language button).
// Run from the repository root:  node tests/phnom_penh_check.js   (needs: npm i --no-save playwright@1)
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
  await p.goto(base+'/phnom-penh/',{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','gro');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','gro');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Sen Sok');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','u15');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Phnom Penh sangkat/.test(await text(p,'#card .refline')),'sangkat card gives the middle sangkat');
  ok(/Rank range/.test(await text(p,'#card')),'sangkat card gives the Gap Index rank range');
  const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w,c.sub])),flat:D.cong.some(c=>c.sk=='ov'&&c.a),
    names:D.cong.map(c=>c.n+' '+(c.sub||'')+' '+(c.w||'')).join('|'),out:D.cong.filter(c=>!c.nt).length,pop:NT.reduce((s,n)=>s+n.m.pop[0],0),nt:NT.length}));
  ok(!/(\+855|\b0)[1-9]\d[\s.-]?\d{3}[\s.-]?\d{3,4}\b|@[a-z0-9-]+\.[a-z]|facebook\.com|fb\.me|instagram|youtube|youtu\.be|t\.me\/|telegram|tiktok|wa\.me/i.test(d.txt),'no phone numbers, e-mail addresses or social media links in the church data');
  ok(!d.flat,'no online-listing address is shown');
  ok(!/jehovah|kingdom hall|latter.day|mormon|\blds\b|new apostolic|true jesus|\btjc\b|goodnews\.kr|good news mission|tabernacle(?! church \(dtc)|apostolic jesus name|church of lord jesus/i.test(d.names),'no non-mainstream group is listed');
  ok(!/\bwat\b|pagoda|វត្ត|mosque|masjid|musalla|shrine|temple|佛堂|furniture|សង្ហារឹម|shop|office|school(?! of)|bible society|ministr|internship|dorm|jesuits/i.test(d.names),'no pagoda, mosque, shrine, shop, office, school or ministry is listed');
  ok(!/(?<!potter's )house church|home church|home of love|\bhome\b/i.test(d.names),'no house church or home gathering is listed');
  ok(d.out===0,'every church is inside a Phnom Penh sangkat');
  ok(d.nt===105,'105 sangkats');
  ok(Math.abs(d.pop-2543729)<1,'sangkat residents add up to 2,543,729 (NIS 2024 projection)');
  ok(!(await p.$('#langsw')),'English only: no language button');
  ok(!/Ho Chi Minh|Vietnam|Kuala|Klang|constituenc|former province|ward or commune/i.test(await p.evaluate(()=>{findings();about();return document.body.innerText+document.querySelector('#findIn').innerText+document.querySelector('#aboutIn').innerText})),'no leftover template words');
  ok(/What the work shows so far/.test(await text(p,'#findIn'))&&/Method and sources/.test(await text(p,'#aboutIn')),'Findings and Method fill in');
  await setSel(p,'#fb','');await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','methodist');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS phnom_penh_check');process.exit(fails?1:0)});
