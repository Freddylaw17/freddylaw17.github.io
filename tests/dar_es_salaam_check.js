// Checks for the Dar es Salaam map, English (/dar-es-salaam/) and Kiswahili (/dar-es-salaam/sw/):
//   1. the London legend and filter behaviour (No colour first, × in the legend, pressed colours, filter notes, middle-area line);
//   2. church and area cards, Findings and Method pages open without a JavaScript error;
//   3. the four usage events reach the Google tag;
//   4. no phone numbers or e-mail addresses in the page data; every church has a family and an area;
//   5. the language button keeps filters and map view; the Kiswahili page has no leftover English interface text, and the two pages link to each other (hreflang).
// Requests to other sites are blocked, so the result does not depend on the network.
// Run from the repository root:  node tests/dar_es_salaam_check.js   (needs: npm i --no-save playwright@1)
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
 sw:{url:'/dar-es-salaam/sw/',other:'https://churchmaps.org/dar-es-salaam/',lang:'sw',cmp:/Inalinganishwa na/,all:/bado zinahesabu makanisa yote [\d,]+/,
     notaff:/haziathiriwi na vichujio vyako/,mid:/katika eneo la kati/,range:/Kiwango cha nafasi/,fb:'Kinondoni'},
 en:{url:'/dar-es-salaam/',other:'https://churchmaps.org/dar-es-salaam/sw/',lang:'en',cmp:/Comparing with/,all:/still count all [\d,]+ churches, not only the [\d,]+ in your list/,
     notaff:/not affected by your filters/,mid:/in the middle area/,range:/Rank range/,fb:'Kinondoni'}};
const ENGLISH_UI=/\b(Churches|Areas|Layers|Findings|Copy link|Copy list|Hide legend|Export image|Zoom in to see|Show them now|All families|Evidence|Placed|Lowest|Highest|Darker areas|too uncertain|Sort: name|Directions|Report a correction)\b/;
(async()=>{const s=await serve(),base='http://127.0.0.1:'+s.address().port,b=await chromium.launch();
 for(const [k,c] of Object.entries(L)){console.log('dar-es-salaam '+k);
  const p=await b.newPage({viewport:{width:1366,height:860},acceptDownloads:true});const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  await p.addInitScript(()=>{try{navigator.clipboard.writeText=()=>Promise.resolve()}catch(e){}});
  try{
   await p.goto(base+c.url,{waitUntil:'load'});await p.waitForTimeout(2500);
   ok((await p.getAttribute('html','lang'))===c.lang,'page language is '+c.lang);
   ok(await p.$('link[rel=alternate][hreflang][href="'+c.other+'"]')!==null,'links to the other language (hreflang)');
   ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
   await setSel(p,'#wm2','etr');ok(c.cmp.test(await text(p,'#wlegend')),'legend names the second measure');
   await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
   await setSel(p,'#wm2','etr');await click(p,'#wmoff');
   ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
   await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
   ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
   await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
   await setSel(p,'#fb',c.fb);ok(c.all.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
   await setSel(p,'#wm','pop');ok(c.notaff.test(await text(p,'#wlegend')),'legend says census colours ignore filters');
   await setSel(p,'#fb','');
   await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(c.mid.test(await text(p,'#card .refline')),'area card gives the middle area');
   ok(c.range.test(await text(p,'#card')),'area card gives the Gap Index rank range');
   const d=await p.evaluate(()=>({n:D.cong.length,fam:D.cong.every(c=>DEN[c.g]),area:D.cong.every(c=>c.p=='none'?c.la==null:NT.some(n=>n.id==c.ni)),
     tel:/\+255|\b0[67]\d{2}[ -]?\d{3}[ -]?\d{3}\b|\b0[67]\d{8}\b/.test(JSON.stringify(D.cong.map(c=>[c.a,c.dn,c.sv]))),mail:/[\w.+-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.sv,c.w]))),
     areas:NT.length,ranked:NT.filter(n=>n.gr).length}));
   ok(d.n>1000&&d.fam&&d.area,'every one of '+d.n+' churches has a family, and every placed church an area');
   ok(!d.tel&&!d.mail,'no phone number or e-mail address in the page data');
   ok(d.areas===102&&d.ranked===102,'102 wards, all 102 with 1,000 or more residents ranked');
   await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','Christ');await p.waitForTimeout(1800);
   await click(p,'#uxcopy');const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!dl,'Export image downloads a picture');
   await click(p,'.views button[data-v="find"]');await p.waitForTimeout(400);ok((await text(p,'#findIn')).length>3000,'Findings page has content');
   await click(p,'.views button[data-v="about"]');await p.waitForTimeout(400);ok((await text(p,'#aboutIn')).length>3000,'Method page has content');
   await click(p,'.views button[data-v="table"]');await p.waitForTimeout(400);await click(p,'.views button[data-v="map"]');
   if(k==='sw'){const ui=await p.evaluate(()=>{const a=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(n.parentElement.closest('script,style,#list,#tbl,#card,.leaflet-control-attribution'))continue;a.push(n.textContent)}
      document.querySelectorAll('[placeholder],[aria-label],[title]').forEach(e=>['placeholder','aria-label','title'].forEach(k=>a.push(e.getAttribute(k)||'')));return a.join(' | ')});
     const m=ui.match(ENGLISH_UI);ok(!m,'no leftover English interface text on the Kiswahili page'+(m?': '+m[0]:''))}
   const ev=await p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));
   for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
   await setSel(p,'#fd','L');await p.evaluate(()=>{S.sel=null;$('#card').hidden=true;hash();map.setView([-6.80,39.27],13)});await p.waitForTimeout(300);
   await Promise.all([p.waitForURL(u=>!u.pathname.endsWith(c.url)||false,{timeout:8000}).catch(()=>{}),click(p,'#langsw')]);await p.waitForTimeout(2500);
   const sw=await p.evaluate(()=>({path:location.pathname,d:S.den,z:map.getZoom(),c:map.getCenter(),h:location.hash}));
   ok(sw.path===new URL(c.other).pathname&&sw.d==='L'&&sw.z===13&&Math.abs(sw.c.lat+6.80)<.01,'language button opens the other language with the same filter and map view');
  }catch(e){ok(false,'check stopped: '+e.message.split('\n')[0])}
  ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));await p.close()}
 const csv=fs.readFileSync(path.join(ROOT,'dar-es-salaam/data/dar_es_salaam_churches.csv'),'utf8');
 ok(!/[\w.+-]+@[\w-]+\.[a-z]{2,}/i.test(csv),'church download has no e-mail address');
 await b.close();s.close();console.log(fails?fails+' FAILED':'PASS dar_es_salaam_check');process.exit(fails?1:0)})();
