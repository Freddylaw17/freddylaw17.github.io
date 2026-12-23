// Checks the Bangkok map keeps the London legend, filter and usage-count behaviour (same checks as parity_check.js
// for Sydney), and the Bangkok privacy and scope rules:
//   no phone numbers or e-mail addresses in the church data, no housing-estate, flat or room address shown, no non-mainstream
//   group listed, every church inside a Bangkok subdistrict, and subdistrict residents add up to the 2025 census total (8,890,112).
// Both the English page (/bangkok/) and the Thai page (/bangkok/th/) are checked; the Thai one also for English words left in its interface.
// Run from the repository root:  node tests/bangkok_check.js   (needs: npm i --no-save playwright@1)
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
const PAGES=[
 {url:'/bangkok/',bor:'Bang Rak',reComp:/Comparing with/,reAll:/still count all [\d,]+ churches, not only the [\d,]+ in your list/,reFilt:/not affected by your filters/,reMid:/in the middle Bangkok subdistrict/,reRange:/Rank range/,other:/\/bangkok\/th\/#/,eng:null},
 {url:'/bangkok/th/',bor:'บางรัก',reComp:/เปรียบเทียบกับ/,reAll:/สีพื้นที่ยังนับคริสตจักรทั้งหมด [\d,]+ แห่ง ไม่ใช่เฉพาะ [\d,]+ แห่งในรายการของคุณ/,reFilt:/ไม่เปลี่ยนตามตัวกรองของคุณ/,reMid:/ในแขวงที่อยู่ตรงกลางของกรุงเทพฯ/,reRange:/ช่วงอันดับ/,other:/\/bangkok\/#/,eng:/\b(churches|church|Show|Hide|District|Subdistrict|Residents|Rank|Colour|Source|Placed|listing|not placed)\b/}];
srv.listen(0,'127.0.0.1',async()=>{const base='http://127.0.0.1:'+srv.address().port,b=await chromium.launch();
 for(const P of PAGES){console.log('page '+P.url);
 try{const p=await b.newPage({viewport:{width:1366,height:860}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  await p.addInitScript(()=>{try{navigator.clipboard.writeText=()=>Promise.resolve()}catch(e){}});
  await p.goto(base+P.url,{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','chg');ok(P.reComp.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','chg');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb',P.bor);ok(P.reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','chg');ok(P.reFilt.test(await text(p,'#wlegend')),'legend says ward colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(P.reMid.test(await text(p,'#card .refline')),'subdistrict card gives the middle subdistrict');
  ok(P.reRange.test(await text(p,'#card')),'subdistrict card gives the Gap Index rank range');
  const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.sub,c.w.replace(/^https?:\/\/(www\.)?youtube\.com\/@[\w.-]+$/,'')])),flat:D.cong.some(c=>c.g!='C'&&/หมู่บ้าน|village|mansion|แมนชั่น|mu ?ban|condo|คอนโด|\b(room no|flat no)\b/i.test(c.a)),
    names:D.cong.map(c=>c.n).join('|'),out:D.cong.filter(c=>!c.nt).length,pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}));
  ok(!/\+66|\b0[2-9]\d?[\s-]?\d{3}[\s-]?\d{4}\b|@[a-z0-9-]+\.[a-z]/i.test(d.txt),'no phone numbers or e-mail addresses in the church data');
  ok(!d.flat,'no housing-estate, flat or room address is shown (Catholic parish churches are public buildings and keep theirs)');
  ok(!/jehovah|kingdom hall|latter|mormon|\blds\b|วิสุทธิชน|พยานพระยะโฮวา|witness lee|shincheonji|ซินชอนจี|true jesus|สัจจวาทะ|iglesia ni cristo|world mission society|สมาคมมิชชั่นโลก|สถานที่ประชุมคริสตจักร/i.test(d.names),'no non-mainstream group is listed');
  ok(d.out===0,'every church is inside a Bangkok subdistrict');
  ok(Math.abs(d.pop-8890112)<200,'subdistrict residents add up to 8,890,112 (2025 census, preliminary)');
  await setSel(p,'#fb','');await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','silom');await p.waitForTimeout(1800);
  ok((await p.$$eval('#list .rowb',a=>a.length))>0,'search "silom" finds churches');
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  await p.evaluate(()=>{const a=document.querySelector('#langsw');a.addEventListener('click',e=>e.preventDefault());a.click()});
  ok(P.other.test(await p.$eval('#langsw',a=>a.href))&&/q=silom/.test(await p.$eval('#langsw',a=>a.href)),'language button links to the other language and keeps the map view');
  ok((await p.$$eval('link[rel=alternate][hreflang]',a=>a.length))===3,'hreflang links for English, Thai and x-default');
  if(P.eng){const ui=await p.evaluate(()=>{setView('map');const ids=['.topbar','.notice','.uxtabs','#pane-c .pad','#wlegend','.mapbtns'];return ids.map(s=>{const e=document.querySelector(s);return e?e.innerText:''}).join(' ')});
   const m=ui.match(P.eng);ok(!m,'no English words left in the Thai interface'+(m?': '+m[0]:''))}
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));await p.close();
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS bangkok_check');process.exit(fails?1:0)});
