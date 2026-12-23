// Checks for the São Paulo map, English (/sao-paulo/) and Portuguese (/sao-paulo/pt/):
//   1. the London legend and filter behaviour (No colour first, × in the legend, pressed colours, filter notes, middle-district line);
//   2. church and district cards, Findings and Method pages open without a JavaScript error;
//   3. the four usage events reach the Google tag;
//   4. privacy and scope: no phone numbers, e-mail addresses or messaging links in the page data or downloads,
//      no non-mainstream group by name, every church has a family and a district;
//   5. phone speed: with 21,000+ churches, only points near the view are drawn and the table shows at most 500 rows;
//   6. the language button keeps filters and the map view; the Portuguese page has no leftover English interface text.
// Requests to other sites are blocked, so the result does not depend on the network.
// Run from the repository root:  node tests/sao_paulo_check.js   (needs: npm i --no-save playwright@1)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..');
const TYPES={html:'text/html; charset=utf-8',js:'text/javascript',css:'text/css',json:'application/json',png:'image/png',csv:'text/csv',geojson:'application/json'};
const serve=()=>new Promise(res=>{const s=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'content-type':TYPES[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1',()=>res(s))});
let fails=0;const ok=(c,m)=>{console.log((c?'  ok   ':'  FAIL ')+m);if(!c)fails++};
const setSel=(p,sel,v)=>p.evaluate(([s,v])=>{const o=document.querySelector(s);o.value=v;o.dispatchEvent(new Event('change',{bubbles:true}))},[sel,v]);
const click=(p,sel)=>p.evaluate(s=>{const b=document.querySelector(s);if(!b)throw new Error('missing '+s);b.click()},sel);
const text=(p,sel)=>p.evaluate(s=>{const e=document.querySelector(s);return e?e.innerText.replace(/\s+/g,' '):''},sel);
const L={
 en:{url:'/sao-paulo/',other:'/sao-paulo/pt/',lang:'en',cmp:/Comparing with/,all:/still count all [\d,]+ churches, not only the [\d,]+ in your list/,
     notaff:/not affected by your filters/,mid:/in the middle area/,range:/Rank range/},
 pt:{url:'/sao-paulo/pt/',other:'/sao-paulo/',lang:'pt-BR',cmp:/Comparando com/,all:/continuam contando todas as [\d.]+ igrejas, não só as [\d.]+ da sua lista/,
     notaff:/não mudam com os filtros/,mid:/no distrito mediano/,range:/Faixa de posição/}};
const ENGLISH_UI=/\b(Churches|Areas|Layers|Findings|Copy link|Copy list|Hide legend|Export image|Zoom in to see|Show them now|All families|Evidence|Placed|Lowest|Highest|Darker areas|too uncertain|Sort: name|Directions|Report a correction|Residents|Subprefecture|District)\b/;
const NOT_MAINSTREAM=/latter[- ]day|jehovah'?s witness|testemunhas de jeov|santos dos [uú]ltimos|\bm[oó]rmon|tabern[aá]culo da f[eé]|pentecostal unida|voz da verdade|ci[eê]ncia crist|christian science|centro esp[ií]rita|umbanda|candombl/i;
const PHONE=/\+55|\(?\b\d{2}\)?\s?9\d{4}[-\s]?\d{4}\b|wa\.me|whatsapp/i,MAIL=/[\w.+-]+@[\w-]+\.[a-z]{2,}/i;
(async()=>{const s=await serve(),base='http://127.0.0.1:'+s.address().port,b=await chromium.launch();
 for(const [k,c] of Object.entries(L)){console.log('sao-paulo '+k);
  const p=await b.newPage({viewport:{width:1366,height:860},acceptDownloads:true});const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  await p.addInitScript(()=>{try{navigator.clipboard.writeText=()=>Promise.resolve()}catch(e){}});
  try{
   await p.goto(base+c.url,{waitUntil:'load'});await p.waitForTimeout(2500);
   ok((await p.getAttribute('html','lang'))===c.lang,'page language is '+c.lang);
   ok(await p.$('link[rel=alternate][hreflang][href="https://churchmaps.org'+c.other+'"]')!==null,'links to the other language (hreflang)');
   ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
   await setSel(p,'#wm2','pov');ok(c.cmp.test(await text(p,'#wlegend')),'legend names the second measure');
   await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
   await setSel(p,'#wm2','pov');await click(p,'#wmoff');
   ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
   const all=await p.evaluate(()=>[SHOWN.size,D.cong.length]);ok(all[0]===all[1],'with no area colours every church is drawn at city zoom ('+all[0]+')');
   await p.evaluate(()=>{map.setView([-23.55,-46.635],15)});await p.waitForTimeout(600);
   const near=await p.evaluate(()=>SHOWN.size);ok(near>0&&near<3000,'zoomed in, only churches near the view are drawn ('+near+')');
   await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
   ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
   await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
   await setSel(p,'#fb','Sé');ok(c.all.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
   await setSel(p,'#wm','sa');ok(c.notaff.test(await text(p,'#wlegend')),'legend says census colours ignore filters');
   await setSel(p,'#fb','');
   await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(c.mid.test(await text(p,'#card .refline')),'district card gives the middle district');
   ok(c.range.test(await text(p,'#card')),'district card gives the Gap Index rank range');
   const d=await p.evaluate(([ph,ml,nm])=>{const P=new RegExp(ph,'i'),M=new RegExp(ml,'i'),X=new RegExp(nm,'i');return {n:D.cong.length,fam:D.cong.every(c=>DEN[c.g]),area:D.cong.every(c=>c.ni&&c.nt),
     tel:P.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.cen,c.w]))),mail:M.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.cen,c.w]))),
     nm:D.cong.filter(c=>X.test(c.n)).map(c=>c.n).slice(0,3),areas:NT.length,ranked:NT.filter(n=>n.gr).length,pop:NT.reduce((s,n)=>s+n.m.pop[0],0)}},[PHONE.source,MAIL.source,NOT_MAINSTREAM.source]);
   ok(d.n>20000&&d.fam&&d.area,'every one of '+d.n+' churches has a family and a district');
   ok(!d.tel&&!d.mail,'no phone number, messaging link or e-mail address in the page data');
   ok(!d.nm.length,'no non-mainstream group or other religion by name'+(d.nm.length?': '+d.nm.join(', '):''));
   ok(d.areas===96&&d.ranked===96&&d.pop===11451999,'96 districts, all ranked, residents add up to the census total');
   await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','batista');await p.waitForTimeout(1800);
   await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
   await click(p,'.views button[data-v="find"]');await p.waitForTimeout(400);ok((await text(p,'#findIn')).length>3000,'Findings page has content');
   await click(p,'.views button[data-v="about"]');await p.waitForTimeout(400);ok((await text(p,'#aboutIn')).length>3000,'Method page has content');
   await p.evaluate(()=>{const q=document.querySelector('#q');q.value='';q.dispatchEvent(new Event('input'))});await p.evaluate(()=>{TCAP=500});await click(p,'.views button[data-v="table"]');await p.waitForTimeout(400);
   ok((await p.$$eval('#tbl tbody tr',a=>a.length))===500,'the table shows at most 500 rows on a phone or computer');await click(p,'.views button[data-v="map"]');
   if(k==='pt'){const ui=await p.evaluate(()=>{const a=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(n.parentElement.closest('script,style,#list,#tbl,#card,.leaflet-control-attribution,noscript'))continue;a.push(n.textContent)}
      document.querySelectorAll('[placeholder],[aria-label],[title]').forEach(e=>['placeholder','aria-label','title'].forEach(k=>a.push(e.getAttribute(k)||'')));return a.join(' | ')});
     const m=ui.match(ENGLISH_UI);ok(!m,'no leftover English interface text on the Portuguese page'+(m?': '+m[0]:''))}
   const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
   for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
   await setSel(p,'#fd','B');await p.evaluate(()=>{S.sel=null;$('#card').hidden=true;map.setView([-23.6,-46.7],13)});await p.waitForTimeout(500);
   await Promise.all([p.waitForURL(u=>u.pathname===c.other,{timeout:8000}).catch(()=>{}),click(p,'#langsw')]);await p.waitForTimeout(2500);
   const sw=await p.evaluate(()=>({path:location.pathname,d:S.den,z:map.getZoom(),c:map.getCenter()}));
   ok(sw.path===c.other&&sw.d==='B'&&sw.z===13&&Math.abs(sw.c.lat+23.6)<.01&&Math.abs(sw.c.lng+46.7)<.01,'language button opens the other language with the same filter and map view');
  }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));await p.close()}
 for(const f of ['sao_paulo_churches.csv','sao_paulo_districts.csv']){const t=fs.readFileSync(path.join(ROOT,'sao-paulo/data',f),'utf8');
  ok(!MAIL.test(t)&&!PHONE.test(t),f+' has no e-mail address, phone number or messaging link')}
 await b.close();s.close();console.log(fails?fails+' FAILED':'PASS sao_paulo_check');process.exit(fails?1:0)})();
