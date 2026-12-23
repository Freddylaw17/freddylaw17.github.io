// Checks the Casablanca map (English /casablanca/ and French /casablanca/fr/) keeps the London legend, filter and
// usage-count behaviour, and the Casablanca safety and scope rules:
//   only the hand-checked church buildings that are officially recognised, publicly listed and open are shown
//   (ALLOW list below: a new church needs an official public source and an update here; never a house church,
//   a converts' group or any private gathering), no phone numbers, e-mail addresses, street addresses, service times
//   or personal names in the church data, every church has at least two source links,
//   and area residents add up to the HCP 2024 census total for the four prefectures and provinces (4,750,204).
// Run from the repository root:  node tests/casablanca_check.js   (needs: npm i --no-save playwright@1)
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
  await p.goto(base+'/casablanca/',{waitUntil:'load'});await p.waitForTimeout(2500);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','men');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','men');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','road');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Nouaceur');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Casablanca area/.test(await text(p,'#card .refline')),'area card gives the middle area');
  ok(/Rank range/.test(await text(p,'#card')),'area card gives the distance-gap rank range');
  const ALLOW='CAS01@33.583,-7.616 CAS02@33.593,-7.606 CAS03@33.591,-7.641 CAS04@33.558,-7.637 CAS05@33.577,-7.658 CAS06@33.707,-7.398 CAS07@33.595,-7.621 CAS08@33.595,-7.606 CAS09@33.582,-7.623 CAS10@33.582,-7.613';
  const FAMS=['C','A','P','O'];
  const chk=async(lang)=>{const d=await p.evaluate(()=>({txt:JSON.stringify(D.cong.map(c=>[c.n,c.a,c.t,c.w,c.note,c.src,c.ev,c.lt])),src:D.cong.every(c=>c.src&&c.src.length>1),
    ok:D.cong.map(c=>c.id+'@'+c.la.toFixed(3)+','+c.lo.toFixed(3)).sort().join(' '),fam:D.cong.map(c=>c.g),addr:D.cong.some(c=>c.a||c.z),
    pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}));
   ok(!/\+?212[\s-]?\d|\b0[5-7][\s.-]?\d{2}[\s.-]?\d{2}[\s.-]?\d{2}[\s.-]?\d{2}\b|@[a-z0-9-]+\.[a-z]/i.test(d.txt),lang+': no phone numbers or e-mail addresses in the church data');
   ok(!/\b\d{1,2}[:h]\d{2}\b|\b(father|p[eè]re|pastor|pasteur|rev\.?|reverend|imam|sister|s[oœ]ur|fr\.)\s+[A-Z]/i.test(d.txt),lang+': no service times or clergy names in the church data');
   ok(!d.addr,lang+': no street addresses in the church data');
   ok(/house church|[ée]glise de maison|maison|converts?\b|convertis|underground|clandestin|secret/i.test(d.txt)===false,lang+': nothing about house churches, converts or private gatherings in the church data');
   ok(d.src,lang+': every church has at least two source links');
   ok(d.fam.every(g=>FAMS.includes(g)),lang+': every church is Catholic, Anglican, Protestant (EEAM) or Orthodox');
   ok(d.ok===ALLOW,lang+': only the 10 hand-checked, officially recognised church buildings are shown (a new church needs an official source and an update here)');
   ok(d.pop===4750204,lang+': area residents add up to 4,750,204 (HCP RGPH 2024)');};
  await chk('en');
  await setSel(p,'#fb','');await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','anglican');await p.waitForTimeout(1800);
  ok(/1 of 10/.test(await text(p,'#count')),'search finds the Anglican church');
  await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
  const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
  for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));
  await p.goto(base+'/casablanca/fr/#m=road',{waitUntil:'load'});await p.waitForTimeout(2500);
  await chk('fr');
  ok((await p.$eval('#langsw',a=>a.getAttribute('href')))!=null&&/English/.test(await text(p,'#langsw')),'fr: language button leads back to English');
  ok(/Seulement les églises officiellement reconnues/.test(await text(p,'.notice')),'fr: notice is in French');
  ok(!errs.length,'fr: no JavaScript error'+(errs.length?': '+errs[0]:''));
 }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
 await b.close();srv.close();console.log(fails?fails+' FAILED':'PASS casablanca_check');process.exit(fails?1:0)});
