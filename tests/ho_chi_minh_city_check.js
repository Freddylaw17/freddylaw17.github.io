// Checks the Ho Chi Minh City map keeps the London legend, filter and usage-count behaviour (same checks as parity_check.js),
// and the Ho Chi Minh City privacy, safety and scope rules:
//   no phone numbers or e-mail addresses in the church data, no listing address shown, no non-mainstream group
//   listed, no home gathering ("điểm nhóm", "tư gia", "tư thất"), every Protestant church either a mapped church building
//   or named in a recognised body, every church inside a ward or commune, and residents add up to 14,002,598.
// Run from the repository root:  node tests/ho_chi_minh_city_check.js   (needs: npm i --no-save playwright@1)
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
  await p.goto(base+'/ho-chi-minh-city/',{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','gro');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','gro');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Former Bình Dương');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','u15');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Ho Chi Minh City ward or commune/.test(await text(p,'#card .refline')),'ward card gives the middle ward');
  ok(/Rank range/.test(await text(p,'#card')),'ward card gives the Gap Index rank range');
  const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w,c.sub])),flat:D.cong.some(c=>c.sk=='ov'&&c.a),
    names:D.cong.map(c=>c.n).join('|'),out:D.cong.filter(c=>!c.nt).length,prot:D.cong.filter(c=>c.g!='C'&&c.g!='O'&&c.p!='building'&&!c.dn).length,pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}));
  ok(!/(\+84|\b0)[35789]\d[\s.-]?\d{3}[\s.-]?\d{4}\b|\b0\d{2,3}[\s.-]\d{3,4}[\s.-]?\d{4}\b|@[a-z0-9-]+\.[a-z]/i.test(d.txt),'no phone numbers or e-mail addresses in the church data');
  ok(!d.flat,'no online-listing address is shown');
  ok(!/jehovah|giê-hô-va|kingdom hall|latter|thánh hữu ngày sau|mormon|world mission society|đức chúa trời mẹ|shincheonji|true jesus|cao đài|chùa /i.test(d.names),'no non-mainstream group is listed');
  ok(!/điểm nhóm|tư gia|tư thất|nhà thờ họ |nhà thờ tộc/i.test(d.names),'no home gathering or clan hall is listed');
  ok(d.prot===0,'every Protestant church is a mapped church building or named in a recognised body');
  ok(d.out===0,'every church is inside a ward or commune');
  ok(Math.abs(d.pop-14002598)<200,'ward residents add up to 14,002,598 (official total)');
  await setSel(p,'#fb','');await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','tân định');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS ho_chi_minh_city_check');process.exit(fails?1:0)});
