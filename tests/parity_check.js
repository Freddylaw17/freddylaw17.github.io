// Checks that the New York, Singapore, Seoul, Sydney, Toronto, Dublin, Johannesburg, Paris (English and French), Grand Genève (English and French), Amsterdam (English and Dutch), Bogotá (English and Spanish), Lima (English and Spanish), Santiago (English and Spanish), Brussels (English, French and Dutch), Luxembourg (English and French), Buenos Aires (English and Spanish), Madrid (English and Spanish), Milan (English and Italian), Mexico City (English and Spanish), Lisbon (English and Portuguese), Buenos Aires (English and Spanish), Tokyo and Shenzhen maps keep the legend, filter and usage-count behaviour
// that the London map introduced on 10, 11 and 18 December 2026:
//   1. a × in the map legend turns the area colours off, and "No colours" is the first choice of measure;
//   2. turning the colours off also clears a second comparison measure;
//   3. legend colours are buttons with aria-pressed; a second click clears the highlight;
//   4. with a filter or search on, the legend says the area colours do not follow the filter;
//   5. an area card gives the area's value beside the middle area of the city;
//   6. the Google tag records the four usage events: search, church card opened, image export, link copied;
//   7. no JavaScript error on the way.
// Requests to other sites are blocked, so the result does not depend on the network.
// Run from the repository root:  node tests/parity_check.js   (needs: npm i --no-save playwright@1)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..');
const TYPES={html:'text/html; charset=utf-8',js:'text/javascript',css:'text/css',json:'application/json',svg:'image/svg+xml',png:'image/png',jpg:'image/jpeg',txt:'text/plain',xml:'application/xml'};
const serve=()=>new Promise(res=>{const s=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'content-type':TYPES[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1',()=>res(s))});
let fails=0;const ok=(c,m)=>{console.log((c?'  ok   ':'  FAIL ')+m);if(!c)fails++};
const setSel=(p,sel,v)=>p.evaluate(([s,v])=>{const o=document.querySelector(s);o.value=v;o.dispatchEvent(new Event('change',{bubbles:true}))},[sel,v]);
const click=(p,sel)=>p.evaluate(s=>{const b=document.querySelector(s);if(!b)throw new Error('missing '+s);b.click()},sel);
const text=(p,sel)=>p.evaluate(s=>{const e=document.querySelector(s);return e?e.innerText.replace(/\s+/g,' '):''},sel);
const events=p=>p.evaluate(()=>(window.dataLayer||[]).filter(a=>a[0]==='event').map(a=>a[1]));

async function open(b,base,url){const p=await b.newPage({viewport:{width:1366,height:860}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
 await p.addInitScript(()=>{try{navigator.clipboard.writeText=()=>Promise.resolve()}catch(e){}});
 await p.goto(base+url,{waitUntil:'load'});await p.waitForTimeout(2500);return {p,errs}}

const CITIES={
 async nyc(b,base){const {p,errs}=await open(b,base,'/nyc/');
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','pov');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pov');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Queens');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','pov');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says census colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res);openNta(n,n._l)});ok(/in the middle New York neighbourhood/.test(await text(p,'#card .refline')),'neighbourhood card gives the middle neighbourhood');
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','grace');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}},
 async singapore(b,base){const {p,errs}=await open(b,base,'/singapore/');
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','chr');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','chr');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Tampines');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','hdb12');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says census colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Singapore subzone/.test(await text(p,'#card .refline')),'subzone card gives the middle subzone');
  ok(/Rank range/.test(await text(p,'#card')),'subzone card gives the Gap Index rank range');
  ok(await p.evaluate(()=>D.cong.every(c=>!/#\s*0*([2-9]|[1-9]\d)\s*-\s*\d{3,4}\b/.test(c.a)||/Midview|Tradehub|Building|Centre|Complex|@/i.test(c.a))),'no address of an upper-floor flat is shown');
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','grace');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}},
 async sydney(b,base){const {p,errs}=await open(b,base,'/sydney/');
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','chr');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','chr');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Parramatta');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','disd');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says census colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Sydney local area/.test(await text(p,'#card .refline')),'area card gives the middle local area');
  ok(/Rank range/.test(await text(p,'#card')),'area card gives the Gap Index rank range');
  ok(await p.evaluate(()=>D.cong.every(c=>c.p!='area'||!c.a)),'no street address is shown for a church placed at its suburb centre');
  ok(await p.evaluate(()=>!/\b04\d{2}\s?\d{3}\s?\d{3}\b|@[a-z0-9-]+\.[a-z]/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w,c.sub])))),'no mobile number or e-mail address in the church data');
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','grace');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}},
 async toronto(b,base){const {p,errs}=await open(b,base,'/toronto/');
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','chr');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','chr');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Scarborough');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','lim');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says census colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Toronto neighbourhood/.test(await text(p,'#card .refline')),'area card gives the middle local area');
  ok(/Rank range/.test(await text(p,'#card')),'area card gives the Gap Index rank range');
  ok(await p.evaluate(()=>D.cong.every(c=>c.p!='area'||!c.a)),'no street address is shown for a church placed at its neighbourhood centre');
  ok(await p.evaluate(()=>!/\b\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}\b|@[a-z0-9-]+\.[a-z]/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w,c.sub])))),'no mobile number or e-mail address in the church data');
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','grace');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}},
 async dublin(b,base){const {p,errs}=await open(b,base,'/dublin/');
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','chr');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','chr');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Fingal');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','unemp');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says census colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Dublin electoral division/.test(await text(p,'#card .refline')),'area card gives the middle local area');
  ok(/Rank range/.test(await text(p,'#card')),'area card gives the Gap Index rank range');
  ok(await p.evaluate(()=>D.cong.every(c=>c.p!='area'||!c.a)),'no street address is shown for a church placed at its electoral division centre');
  ok(await p.evaluate(()=>!/(\+353|\b0)\s?8[35-9][\s-]?\d{3}[\s-]?\d{4}\b|@[a-z0-9-]+\.[a-z]/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w,c.sub])))),'no mobile number or e-mail address in the church data');
  ok(await p.evaluate(()=>!/jehov|latter|new apostolic|christian science|unitarian|quaker|friends meeting/i.test(D.cong.map(c=>c.n).join('|'))),'no non-mainstream group is listed');
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','grace');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}},
 async auckland(b,base){const {p,errs}=await open(b,base,'/auckland/');
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','chr');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','chr');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Manurewa');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','dep');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says census colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Auckland statistical area/.test(await text(p,'#card .refline')),'area card gives the middle local area');
  ok(/Rank range/.test(await text(p,'#card')),'area card gives the Gap Index rank range');
  ok(await p.evaluate(()=>D.cong.every(c=>c.p!='area'||!c.a)),'no street address is shown for a church placed at its statistical area centre');
  ok(await p.evaluate(()=>!/(\+64|\b0)\s?2[0-9][\s-]?\d{3}[\s-]?\d{3,5}\b|@[a-z0-9-]+\.[a-z]/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w,c.sub])))),'no mobile number or e-mail address in the church data');
  ok(await p.evaluate(()=>!/jehov|latter|new apostolic|christian science|unitarian|quaker|friends meeting|ratana|ringatu|true jesus/i.test(D.cong.map(c=>c.n).join('|'))),'no non-mainstream group is listed');
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','grace');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}},
 async johannesburg(b,base){const {p,errs}=await open(b,base,'/johannesburg/');
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','inf');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','inf');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Soweto');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','unemp');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says census colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle Johannesburg ward/.test(await text(p,'#card .refline')),'area card gives the middle local area');
  ok(/Rank range/.test(await text(p,'#card')),'area card gives the Gap Index rank range');
  ok(await p.evaluate(()=>D.cong.every(c=>c.ti!='v'||!c.a)),'no street address is shown for a church known only from a business listing');
  ok(await p.evaluate(()=>!/(\+27|\b0)\s?[6-8]\d[\s-]?\d{3}[\s-]?\d{4}\b|@[a-z0-9-]+\.[a-z]/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w,c.sub])))),'no mobile number or e-mail address in the church data');
  ok(await p.evaluate(()=>!/jehov|latter|new apostolic|old apostolic|christian science|unitarian|christadelph|shembe|nazareth baptist|iglesia ni cristo|shincheonji/i.test(D.cong.map(c=>c.n).join('|'))),'no non-mainstream group is listed');
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','grace');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}},
 async seoul(b,base){return seoulCheck(b,base,'/seoul/ko/','강남구',/교회 [\d,]+곳 모두를 셉니다/,/필터의 영향을 받지 않습니다/,/서울 중간 행정동/,/순위 범위/)},
 async seoul_en(b,base){return seoulCheck(b,base,'/seoul/','Gangnam-gu',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle Seoul dong/,/Rank range/)},
 async geneva(b,base){return genevaCheck(b,base,'/geneva/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle area/,/Rank range/,/geneva\/fr\/$/)},
 async geneva_fr(b,base){return genevaCheck(b,base,'/geneva/fr/',/comptent toujours les [\d\s\u202f]+ églises/,/ne dépendent pas de vos filtres|ne suivent pas vos filtres/,/dans la zone médiane/,/Fourchette de rang/,/geneva\/$/)},
 async amsterdam(b,base){return amsterdamCheck(b,base,'/amsterdam/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle area/,/Rank range/,/amsterdam\/nl\/$/,null)},
 async amsterdam_nl(b,base){return amsterdamCheck(b,base,'/amsterdam/nl/',/tellen nog steeds alle [\d.]+ kerken, niet alleen de [\d.]+ in uw lijst/,/veranderen niet door uw filters/,/in het middelste gebied/,/Rangbereik/,/amsterdam\/$/,/\b(churches|church list|not placed|residents|Show|Hide|District)\b/)},
 async brussels(b,base){return amsterdamCheck(b,base,'/brussels/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle area/,/Rank range/,/brussels\/fr\/$/,null,'Anderlecht',/brussels\/nl\/$/)},
 async brussels_fr(b,base){return amsterdamCheck(b,base,'/brussels/fr/',/comptent toujours les [\d\s\u202f\u00a0]+ églises, pas seulement les [\d\s\u202f\u00a0]+ de votre liste/,/ne dépendent pas de vos filtres/,/dans la zone médiane/,/Fourchette de rang/,/brussels\/$/,/\b(churches|church list|not placed|residents|Show|Hide|Neighbourhood|Brussels)\b/,'Anderlecht',/brussels\/nl\/$/)},
 async brussels_nl(b,base){return amsterdamCheck(b,base,'/brussels/nl/',/tellen nog steeds alle [\d.]+ kerken, niet alleen de [\d.]+ in uw lijst/,/veranderen niet door uw filters/,/in het middelste gebied/,/Rangbereik/,/brussels\/$/,/\b(churches|church list|not placed|residents|Show|Hide|District)\b/,'Anderlecht',/brussels\/fr\/$/)},
 async luxembourg(b,base){return amsterdamCheck(b,base,'/luxembourg/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle area/,/Rank range/,/luxembourg\/fr\/$/,null,'Esch-sur-Alzette',null,/jehova|latter|derniers jours|mormon|christian science|science chr[ée]tienne|christengemeinschap|communaut[ée] des chr[ée]tiens|t[ée]moins de j[ée]hovah|zeugen jehovas|iglesia ni cristo|ess[ée]nien|martinis|kimbangu|antoinis|rosicruc|unification/)},
 async luxembourg_fr(b,base){return amsterdamCheck(b,base,'/luxembourg/fr/',/comptent toujours les [\d\s\u202f\u00a0]+ églises, pas seulement les [\d\s\u202f\u00a0]+ de votre liste/,/ne dépendent pas de vos filtres/,/dans la zone médiane/,/Fourchette de rang/,/luxembourg\/$/,/\b(churches|church list|not placed|residents|Show|Hide|Commune or quartier)\b/,'Esch-sur-Alzette',null,/jehova|latter|derniers jours|mormon|christian science|science chr[ée]tienne|christengemeinschap|communaut[ée] des chr[ée]tiens|t[ée]moins de j[ée]hovah|zeugen jehovas|iglesia ni cristo|ess[ée]nien|martinis|kimbangu|antoinis|rosicruc|unification/)},
 async lisbon(b,base){return lisbonCheck(b,base,'/lisbon/','Lisbon',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle area/,/Rank range/,/lisbon\/pt\/(#.*)?$/,null)},
 async lisbon_pt(b,base){return lisbonCheck(b,base,'/lisbon/pt/','Lisboa',/continuam a contar todas as [\d\s\u00a0]+ igrejas, não só as [\d\s\u00a0]+ da sua lista/,/não mudam com os filtros/,/na freguesia mediana/,/Intervalo de posições/,/lisbon\/(#.*)?$/,/\b(churches|church list|not placed|residents|Show|Hide|Parish|Municipality|listed)\b/)},
 async buenos_aires(b,base){return buenosAiresCheck(b,base,'/buenos-aires/','La Matanza',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle area/,/Rank range/,/buenos-aires\/es\/(#.*)?$/,null)},
 async buenos_aires_es(b,base){return buenosAiresCheck(b,base,'/buenos-aires/es/','La Matanza',/siguen contando las [\d.]+ iglesias, no solo las [\d.]+ de su lista/,/no cambian con los filtros/,/en la zona central/,/Intervalo de puestos/,/buenos-aires\/(#.*)?$/,/\b(churches|church list|not placed|residents|Show|Hide|Tract|listed)\b/)},
 async madrid(b,base){return madridCheck(b,base,'/madrid/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle area/,/Rank range/,/madrid\/es\/$/,null)},
 async madrid_es(b,base){return madridCheck(b,base,'/madrid/es/',/siguen contando las [\d.]+ iglesias, no solo las [\d.]+ de su lista/,/no cambian con los filtros/,/en la zona central/,/Intervalo de puestos/,/madrid\/$/,/\b(churches|church list|not placed|residents|Show|Hide|District|Neighbourhood|listed)\b/)},
 async milan(b,base){return milanCheck(b,base,'/milan/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle area/,/Rank range/,/milan\/it\/(#.*)?$/,null)},
 async milan_it(b,base){return milanCheck(b,base,'/milan/it/',/contano comunque tutte le [\d.]+ chiese, non solo le [\d.]+ del tuo elenco/,/non cambiano con i filtri/,/nella zona centrale/,/Intervallo di posizione/,/milan\/(#.*)?$/,/\b(churches|church list|not placed|residents|Show|Hide|District|Neighbourhood|listed)\b/)},
 async santiago(b,base){return santiagoCheck(b,base,'/santiago/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle neighbourhood/,/Rank range/,/santiago\/es\/#/,null)},
 async santiago_es(b,base){return santiagoCheck(b,base,'/santiago/es/',/siguen contando las [\d.]+ iglesias, no solo las [\d.]+ de su lista/,/filtros no (cambian|los cambian)/,/en la zona mediana/,/Rango de posiciones/,/santiago\/#/,/\b(churches|church list|not placed|residents|Show|Hide|Neighbourhood|listed|near|zone)\b/)},
 async bogota(b,base){return bogotaCheck(b,base,'/bogota/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle neighbourhood/,/Rank range/,/bogota\/es\/#/,null)},
 async bogota_es(b,base){return bogotaCheck(b,base,'/bogota/es/',/siguen contando las [\d.]+ iglesias, no solo las [\d.]+ de su lista/,/filtros no (cambian|los cambian)/,/en el sector mediano/,/Rango de posiciones/,/bogota\/#/,/\b(churches|church list|not placed|residents|Show|Hide|Neighbourhood|listed)\b/)},
 async caracas(b,base){return caracasCheck(b,base,'/caracas/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle area/,/Rank range/,/caracas\/es\/#/,null)},
 async caracas_es(b,base){return caracasCheck(b,base,'/caracas/es/',/siguen contando las [\d.,]+ iglesias, no solo las [\d.,]+ de su lista/,/filtros no (cambian|los cambian)/,/en la zona mediana/,/Rango de posiciones/,/caracas\/#/,/\b(churches|church list|not placed|residents|Show|Hide|Neighbourhood|Area|listed)\b/)},
 async havana(b,base){return havanaCheck(b,base,'/havana/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle area/,/Rank range/,/havana\/es\/#/,null)},
 async havana_es(b,base){return havanaCheck(b,base,'/havana/es/',/siguen contando las [\d.,]+ iglesias, no solo las [\d.,]+ de su lista/,/filtros no (cambian|los cambian)/,/en la zona mediana/,/Rango de posiciones/,/havana\/#/,/\b(churches|church list|not placed|residents|Show|Hide|Neighbourhood|Area|listed)\b/)},
 async lima(b,base){return limaCheck(b,base,'/lima/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle area/,/Rank range/,/lima\/es\/#/,null)},
 async lima_es(b,base){return limaCheck(b,base,'/lima/es/',/siguen contando las [\d,]+ iglesias, no solo las [\d,]+ de su lista/,/filtros no (cambian|los cambian)/,/en la zona mediana/,/Rango de posiciones/,/lima\/#/,/\b(churches|church list|not placed|residents|Show|Hide|Neighbourhood|Area|listed)\b/)},
 async mexico_city(b,base){return mexicoCheck(b,base,'/mexico-city/',/still count all [\d,]+ churches, not only the [\d,]+ in your list/,/not affected by your filters/,/in the middle neighbourhood/,/Rank range/,/mexico-city\/es\/#/,null)},
 async mexico_city_es(b,base){return mexicoCheck(b,base,'/mexico-city/es/',/siguen contando las [\d,]+ iglesias, no solo las [\d,]+ de su lista/,/filtros no (cambian|los cambian)/,/en la zona mediana/,/Rango de posiciones/,/mexico-city\/#/,/\b(churches|church list|not placed|residents|Show|Hide|Neighbourhood|listed)\b/)},
 async paris_fr(b,base){const {p,errs}=await open(b,base,'/paris/fr/');
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','pov');ok(/Comparé avec/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pov');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Montreuil');ok(/comptent toujours les [\d\u202f ]+ églises, pas seulement les [\d\u202f ]+ de votre liste/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','pov');ok(/ne dépendent pas de vos filtres/.test(await text(p,'#wlegend')),'legend says census colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/dans le quartier médian/.test(await text(p,'#card .refline')),'neighbourhood card gives the middle neighbourhood');
  ok(/Fourchette de rang/.test(await text(p,'#card')),'neighbourhood card gives the Gap Index rank range');
  ok(await p.evaluate(()=>D.cong.every(c=>!/\b(chez|c\/o|mr|mme|monsieur|madame|appt|appartement|etage|étage|escalier)\b/i.test((c.a||'')+' '+c.n))),'no private home address or person is shown');
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','grace');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}},
 async paris(b,base){const {p,errs}=await open(b,base,'/paris/');
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','pov');ok(/Comparing with/.test(await text(p,'#wlegend')),'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pov');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Montreuil');ok(/still count all [\d,]+ churches, not only the [\d,]+ in your list/.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','pov');ok(/not affected by your filters/.test(await text(p,'#wlegend')),'legend says census colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(/in the middle neighbourhood/.test(await text(p,'#card .refline')),'neighbourhood card gives the middle neighbourhood');
  ok(/Rank range/.test(await text(p,'#card')),'neighbourhood card gives the Gap Index rank range');
  ok(await p.evaluate(()=>D.cong.every(c=>!/\b(chez|c\/o|mr|mme|monsieur|madame|appt|appartement|etage|étage|escalier)\b/i.test((c.a||'')+' '+c.n))),'no private home address or person is shown');
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','grace');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}},
 async tokyo(b,base){const {p,errs}=await open(b,base,'/tokyo/');
  await click(p,'#results [data-church]');await p.waitForTimeout(500);await click(p,'[data-act=back]').catch(()=>{});await p.waitForTimeout(300);
  ok(/Darker wards/.test(await text(p,'#legend')),'legend says which way the colours run');
  await click(p,'#legend [data-act=shade][data-band="2"]');ok((await p.$eval('#legend [data-band="2"]',e=>e.getAttribute('aria-pressed')))==='true','legend colour is pressed after a click');
  await click(p,'#legend [data-act=shade][data-band="2"]');ok((await p.$eval('#legend [data-band="2"]',e=>e.getAttribute('aria-pressed')))==='false','second click clears the highlight');
  await p.fill('#query','grace');await p.waitForTimeout(1800);ok(/not affected by your filters/.test(await text(p,'#legend')),'legend says ward colours ignore filters');
  await click(p,'#legend [data-act=wcoloff]');ok(/No ward colours/.test(await text(p,'#legend'))&&/nocol=1/.test(await p.evaluate(()=>location.hash)),'× turns ward colours off and the link keeps it');
  await click(p,'#legend [data-act=change]');await p.waitForTimeout(200);ok((await p.$eval('#metric',s=>s.options[0].value+'|'+s.value))==='off|off','first measure choice is "No ward colours"');
  await setSel(p,'#metric','foreign');await p.waitForTimeout(300);ok(/Foreign resident share/.test(await text(p,'#legend')),'choosing a measure turns colours back on');
  await click(p,'[data-profile]');await p.waitForTimeout(500);ok(/in the middle ward of the 23/.test(await text(p,'.refline')),'ward card gives the middle ward');
  await click(p,'[data-act=share]');await click(p,'[data-act=export]');await p.waitForTimeout(1200);
  return {p,errs}},
 async shenzhen(b,base){const {p,errs}=await open(b,base,'/shenzhen/');
  ok((await p.$eval('#metric',s=>s.options[0].value))==='off','first measure choice is "No area colours"');
  ok(/Darker subdistricts are higher/.test(await text(p,'#mlbody')),'legend says which way the colours run');
  await click(p,'#mlbody [data-hl="2"]');ok((await p.$eval('#mlbody [data-hl="2"]',e=>e.getAttribute('aria-pressed')))==='true','legend colour is pressed after a click');
  await click(p,'#mlbody [data-hl="2"]');ok((await p.$eval('#mlbody [data-hl="2"]',e=>e.getAttribute('aria-pressed')))==='false','second click clears the highlight');
  await p.fill('#cq','罗湖');await p.waitForTimeout(1800);ok(/count all \d+ church buildings, not only the \d+ in your list/.test(await text(p,'#mlbody')),'legend says index colours count all churches while filtered');
  await setSel(p,'#metric2','p60');await click(p,'#mlbody .bivclr:not(.lgoff)');ok((await p.$eval('#metric2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#metric2','p60');await click(p,'#mlbody .lgoff');
  ok((await p.$eval('#metric',s=>s.value))==='off'&&(await p.$eval('#metric2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#metric','idx');await p.evaluate(()=>card(D.streets.find(x=>x.lv==='street')));ok(/in the middle subdistrict of 74/.test(await text(p,'#card .refline')),'area card gives the middle subdistrict');
  await click(p,'#clist button');await p.waitForTimeout(300);await click(p,'#sharev');await click(p,'#expimg');await p.waitForTimeout(1500);
  return {p,errs}}};

async function seoulCheck(b,base,url,gu,reAll,reFilt,reMid,reRange){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','chr');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','chr');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb',gu);ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','basic');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'dong card gives the middle dong');
  ok(reRange.test(await text(p,'#card')),'dong card gives the Gap Index rank range');
  ok(await p.evaluate(()=>D.cong.every(c=>!/0\d{1,2}-\d{3,4}-\d{4}|01[016789]-?\d{3,4}-?\d{4}|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(c.a+' '+c.w))),'no phone number or e-mail address is shown');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no home address is shown');
  ok(await p.evaluate(()=>!/신천지|하나님의\s?교회|여호와|안식일|몰몬|통일교|만민중앙/.test(D.cong.filter(c=>c.ti=='s').map(c=>c.n+' '+(c.nl||'')).join('|'))),'no non-mainstream group from OpenStreetMap is listed (directory churches belong to mainstream denominations)');
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','교회');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}

async function genevaCheck(b,base,url,reAll,reFilt,reMid,reRange,reOther){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','pov');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pov');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Pays de Gex');ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','pov');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'area card gives the middle area');
  ok(reRange.test(await text(p,'#card')),'area card gives the Gap Index rank range');
  ok(await p.evaluate(()=>!/\+41\s?7\d|\b07[5-9]\s?\d{3}|\+33\s?[67]|\b0[67](\s?\d{2}){4}\b|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w])))),'no phone number or e-mail address in the church data');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no address is shown for a church placed at its commune centre');
  ok(await p.evaluate(()=>!/j[ée]hovah|derniers jours|latter|n[ée]o-?apostolique|christian science/i.test(D.cong.map(c=>c.n).join('|'))),'no non-mainstream group is listed');
  ok(reOther.test(await p.$eval('#langsw',a=>a.href)),'language button links to the other version');
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','saint');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}

async function amsterdamCheck(b,base,url,reAll,reFilt,reMid,reRange,reOther,reEnglish,boro='Zuidoost',reOther2=null,excl=null){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','pov');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pov');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb',boro);ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','pov');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'district card gives the middle district');
  ok(reRange.test(await text(p,'#card')),'district card gives the Gap Index rank range');
  ok(await p.evaluate(()=>Number.isInteger(D.gap.n)&&D.gap.n===NT.filter(n=>n.gr).length),'Gap Index count of ranked districts is a number that matches the ranked districts');
  ok(await p.evaluate(()=>!/\+31\s?6|\b06[\s-]?\d{8}\b|\b06[\s-]\d{2}|\+32\s?4\d|\+352\s?6\d{2}|\b6[2-9]1[\s.]?\d{3}[\s.]?\d{3}\b|\b04\d{2}[\s\/.]?\d{2}[\s.]?\d{2}|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w])))),'no mobile number or e-mail address in the church data');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no address is shown for a church placed at its district centre');
  ok(await p.evaluate(src=>!new RegExp(src,'i').test(D.cong.map(c=>c.n).join('|')),(excl||/jehova|latter|laatste dagen|nieuw-?apostolisch|new apostolic|apostolisch genootschap|christian science|christengemeenschap|t[ée]moins de j[ée]hovah|getuigen van jehova|n[ée]o-?apostolique|kimbangu|antoinis/).source),'no non-mainstream group is listed');
  ok(reOther.test(await p.$eval('#langsw',a=>a.href)),'language button links to the other version');if(reOther2)ok(reOther2.test(await p.$eval('#langsw2',a=>a.href)),'second language button links to the third version');
  await p.evaluate(()=>location.hash='#v=map');await p.waitForTimeout(300);ok(/#/.test(await p.$eval('#langsw',a=>a.href)),'language button keeps the map view');
  if(reEnglish){for(const v of ['map','find','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(200);const t=await p.evaluate(()=>document.querySelector('header').innerText+' '+document.querySelector(S.view=='map'?'.side':S.view=='find'?'#findIn':'#aboutIn').innerText);ok(!reEnglish.test(t),'no leftover English on the '+url+' '+v+' view'+(reEnglish.test(t)?': '+t.match(reEnglish)[0]:''))}await p.evaluate(()=>setView('map'))}
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','kerk');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}

async function mexicoCheck(b,base,url,reAll,reFilt,reMid,reRange,reOther,reEnglish){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','nonc');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','nonc');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Iztapalapa');ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','nonc');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'neighbourhood card gives the middle neighbourhood');
  ok(reRange.test(await text(p,'#card')),'neighbourhood card gives the Gap Index rank range');
  ok(await p.evaluate(()=>!/\+?52\s?1?\s?\(?55\)?[\s.-]?\d{4}[\s.-]?\d{4}|\b\d{2}[\s.-]?\d{4}[\s.-]?\d{4}\b|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.rs,c.w])))),'no phone number or e-mail address in the church data');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no address is shown for a church placed at its neighbourhood centre');
  ok(await p.evaluate(()=>!D.cong.some(c=>/\b(depto|departamento|dpto)\b|\bint\.\s*\w|\binterior\s+\d/i.test(c.a))),'no shown address gives a flat or interior number');
  ok(await p.evaluate(()=>!/testigos de jehov|sal[oó]n (el |del )?reino|latter|[uú]ltimos d[ií]as|mormon|luz del mundo|pentecostal unida|ministerial de jesucristo|universal del reino de dios|ni cristo|espiritualista|santa muerte|israelita/i.test(D.cong.map(c=>c.n+' '+c.rs).join('|'))),'no non-mainstream group is shown');
  const lang=()=>p.evaluate(()=>{const a=document.querySelector('#uxlang');a.addEventListener('click',e=>e.preventDefault(),{once:true});a.click();return a.href});
  await p.evaluate(()=>location.hash='#v=map');await p.waitForTimeout(300);ok(reOther.test(await lang()),'language button links to the other version and keeps the map view');
  if(reEnglish){for(const v of ['map','find','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(200);const t=await p.evaluate(()=>document.querySelector('header').innerText+' '+document.querySelector(S.view=='map'?'.side':S.view=='find'?'#findIn':'#aboutIn').innerText);const m=t.match(reEnglish);ok(!m,'no English words left in the '+v+' view'+(m?': '+m[0]:''))}await p.evaluate(()=>setView('map'))}
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','iglesia');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}

async function bogotaCheck(b,base,url,reAll,reFilt,reMid,reRange,reOther,reEnglish){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','s12');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','s12');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Usme');ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','s12');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'neighbourhood card gives the middle neighbourhood');
  ok(reRange.test(await text(p,'#card')),'neighbourhood card gives the Gap Index rank range');
  ok(await p.evaluate(()=>!/\+?57[\s.-]?\d|\b3[0-2]\d[\s.-]?\d{3}[\s.-]?\d{4}\b|\b60\d[\s.-]?\d{3}[\s.-]?\d{4}\b|\b\d{3}[\s.-]\d{4}\b|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.rs,c.w])))),'no phone number or e-mail address in the church data');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no address is shown for a church placed at its neighbourhood centre');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.ti=='v').every(c=>!c.a)),'no online-listing address is shown');
  ok(await p.evaluate(()=>!D.cong.some(c=>/\b(apto|apartamento|depto|piso|oficina|of\.)\b|\bint\.\s*\w|\binterior\s+\d/i.test(c.a))),'no shown address gives a flat or interior number');
  ok(await p.evaluate(()=>!/testigos de jehov|sal[oó]n (el |del )?reino|latter|[uú]ltimos d[ií]as|mormon|luz del mundo|pentecostal unida|ministerial de jesucristo|universal del reino de dios|ni cristo|espiritualista|santa muerte|israelita|\bipuc\b|pentecost[eé]s unida/i.test(D.cong.map(c=>c.n+' '+c.rs).join('|'))),'no non-mainstream group is shown');
  const lang=()=>p.evaluate(()=>{const a=document.querySelector('#uxlang');a.addEventListener('click',e=>e.preventDefault(),{once:true});a.click();return a.href});
  await p.evaluate(()=>location.hash='#v=map');await p.waitForTimeout(300);ok(reOther.test(await lang()),'language button links to the other version and keeps the map view');
  if(reEnglish){for(const v of ['map','find','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(200);const t=await p.evaluate(()=>document.querySelector('header').innerText+' '+document.querySelector(S.view=='map'?'.side':S.view=='find'?'#findIn':'#aboutIn').innerText);const m=t.match(reEnglish);ok(!m,'no English words left in the '+v+' view'+(m?': '+m[0]:''))}await p.evaluate(()=>setView('map'))}
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','iglesia');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}

async function limaCheck(b,base,url,reAll,reFilt,reMid,reRange,reOther,reEnglish){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','pov');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pov');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Carabayllo');ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','pov');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'area card gives the middle area');
  ok(reRange.test(await text(p,'#card')),'area card gives the Gap Index rank range');
  ok(await p.evaluate(()=>!/\+?51[\s.-]?9\d{2}[\s.-]?\d{3}|\b9\d{2}[\s.-]?\d{3}[\s.-]?\d{3}\b|\(01\)\s?\d{3}|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.rs,c.w])))),'no phone number or e-mail address in the church data');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no address is shown for a church placed at its neighbourhood centre');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.ti=='v').every(c=>!c.a)),'no online-listing address is shown');
  ok(await p.evaluate(()=>!D.cong.some(c=>/\b(apto|apartamento|depto|piso|oficina|of\.)\b|\bint\.\s*\w|\binterior\s+\d/i.test(c.a))),'no shown address gives a flat or interior number');
  ok(await p.evaluate(()=>!/testigos de jehov|sal[oó]n (el |del )?reino|latter|[uú]ltimos d[ií]as|mormon|luz del mundo|pentecostal unida|ministerial de jesucristo|universal del reino de dios|ni cristo|espiritualista|santa muerte|israelita|\bipuc\b|pentecost[eé]s unida|aeminpu|nuevo pacto universal|sociedad misionera mundial|watv/i.test(D.cong.map(c=>c.n+' '+c.rs).join('|'))),'no non-mainstream group is shown');
  const lang=()=>p.evaluate(()=>{const a=document.querySelector('#uxlang');a.addEventListener('click',e=>e.preventDefault(),{once:true});a.click();return a.href});
  await p.evaluate(()=>location.hash='#v=map');await p.waitForTimeout(300);ok(reOther.test(await lang()),'language button links to the other version and keeps the map view');
  if(reEnglish){for(const v of ['map','find','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(200);const t=await p.evaluate(()=>document.querySelector('header').innerText+' '+document.querySelector(S.view=='map'?'.side':S.view=='find'?'#findIn':'#aboutIn').innerText);const m=t.match(reEnglish);ok(!m,'no English words left in the '+v+' view'+(m?': '+m[0]:''))}await p.evaluate(()=>setView('map'))}
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','iglesia');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}

async function caracasCheck(b,base,url,reAll,reFilt,reMid,reRange,reOther,reEnglish){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','u15');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','u15');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Petare');ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','u15');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'area card gives the middle area');
  ok(reRange.test(await text(p,'#card')),'area card gives the Gap Index rank range');
  ok(await p.evaluate(()=>!/\+?58[\s.-]?\(?\d{3}|\b0(212|41[246]|42[46])[\s.-]?\d{3}[\s.-]?\d{2}[\s.-]?\d{2}\b|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.rs,c.w])))),'no phone number or e-mail address in the church data');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no address is shown for a church placed at its neighbourhood centre');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.ti=='v').every(c=>!c.a)),'no online-listing address is shown');
  ok(await p.evaluate(()=>!D.cong.some(c=>/\b(apto|apartamento|depto|piso|oficina|of\.)\b|\bint\.\s*\w|\binterior\s+\d/i.test(c.a))),'no shown address gives a flat or interior number');
  ok(await p.evaluate(()=>!/testigos de jehov|sal[oó]n (el |del )?reino|latter|[uú]ltimos d[ií]as|mormon|luz del mundo|pentecostal unida|ministerial de jesucristo|universal del reino de dios|ni cristo|espiritualista|santa muerte|israelita|\bipuc\b|pentecost[eé]s unida|aeminpu|nuevo pacto universal|sociedad misionera mundial|watv|iglesia universal|nueva era del cristo|yahw|santer|\bipuv\b|osh[uú]n|elegg/i.test(D.cong.map(c=>c.n+' '+c.rs).join('|'))),'no non-mainstream group is shown');
  const lang=()=>p.evaluate(()=>{const a=document.querySelector('#uxlang');a.addEventListener('click',e=>e.preventDefault(),{once:true});a.click();return a.href});
  await p.evaluate(()=>location.hash='#v=map');await p.waitForTimeout(300);ok(reOther.test(await lang()),'language button links to the other version and keeps the map view');
  if(reEnglish){for(const v of ['map','find','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(200);const t=await p.evaluate(()=>document.querySelector('header').innerText+' '+document.querySelector(S.view=='map'?'.side':S.view=='find'?'#findIn':'#aboutIn').innerText);const m=t.match(reEnglish);ok(!m,'no English words left in the '+v+' view'+(m?': '+m[0]:''))}await p.evaluate(()=>setView('map'))}
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','iglesia');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}
async function havanaCheck(b,base,url,reAll,reFilt,reMid,reRange,reOther,reEnglish){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','u15');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','u15');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Playa');ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','u15');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'area card gives the middle area');
  ok(reRange.test(await text(p,'#card')),'area card gives the Gap Index rank range');
  ok(await p.evaluate(()=>!/\+?58[\s.-]?\(?\d{3}|\b0(212|41[246]|42[46])[\s.-]?\d{3}[\s.-]?\d{2}[\s.-]?\d{2}\b|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.rs,c.w])))),'no phone number or e-mail address in the church data');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no address is shown for a church placed at its neighbourhood centre');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.ti=='v').every(c=>!c.a)),'no online-listing address is shown');
  ok(await p.evaluate(()=>!D.cong.some(c=>/\b(apto|apartamento|depto|piso|oficina|of\.)\b|\bint\.\s*\w|\binterior\s+\d/i.test(c.a))),'no shown address gives a flat or interior number');
  ok(await p.evaluate(()=>!/testigos de jehov|sal[oó]n (el |del )?reino|latter|[uú]ltimos d[ií]as|mormon|luz del mundo|pentecostal unida|ministerial de jesucristo|universal del reino de dios|ni cristo|espiritualista|santa muerte|israelita|\bipuc\b|pentecost[eé]s unida|aeminpu|nuevo pacto universal|sociedad misionera mundial|watv|iglesia universal|nueva era del cristo|yahw|santer|\bipuv\b|osh[uú]n|elegg/i.test(D.cong.map(c=>c.n+' '+c.rs).join('|'))),'no non-mainstream group is shown');
  const lang=()=>p.evaluate(()=>{const a=document.querySelector('#uxlang');a.addEventListener('click',e=>e.preventDefault(),{once:true});a.click();return a.href});
  await p.evaluate(()=>location.hash='#v=map');await p.waitForTimeout(300);ok(reOther.test(await lang()),'language button links to the other version and keeps the map view');
  if(reEnglish){for(const v of ['map','find','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(200);const t=await p.evaluate(()=>document.querySelector('header').innerText+' '+document.querySelector(S.view=='map'?'.side':S.view=='find'?'#findIn':'#aboutIn').innerText);const m=t.match(reEnglish);ok(!m,'no English words left in the '+v+' view'+(m?': '+m[0]:''))}await p.evaluate(()=>setView('map'))}
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','iglesia');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}
async function santiagoCheck(b,base,url,reAll,reFilt,reMid,reRange,reOther,reEnglish){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','norel');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','norel');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Puente Alto');ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','norel');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'neighbourhood card gives the middle neighbourhood');
  ok(reRange.test(await text(p,'#card')),'neighbourhood card gives the Gap Index rank range');
  ok(await p.evaluate(()=>!/\+56[\s.-]?\d|\b9[\s.-]?\d{4}[\s.-]?\d{4}\b|\b2[\s.-]?\d{4}[\s.-]?\d{4}\b|\b\d{3}[\s.-]\d{4}\b|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.rs,c.w])))),'no phone number or e-mail address in the church data');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no address is shown for a church placed at its neighbourhood centre');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.ti=='v').every(c=>!c.a)),'no online-listing address is shown');
  ok(await p.evaluate(()=>!D.cong.some(c=>/\b(apto|apartamento|depto|piso|oficina|of\.)\b|\bint\.\s*\w|\binterior\s+\d/i.test(c.a))),'no shown address gives a flat or interior number');
  ok(await p.evaluate(()=>!/testigos de jehov|sal[oó]n (el |del )?reino|latter|[uú]ltimos d[ií]as|mormon|luz del mundo|pentecostal unida|ministerial de jesucristo|universal del reino de dios|ni cristo|espiritualista|santa muerte|israelita|\bipuc\b|pentecost[eé]s unida|internacional de cristo|cristadelf|nueva apost[oó]lica/i.test(D.cong.map(c=>c.n+' '+c.rs).join('|'))),'no non-mainstream group is shown');
  const lang=()=>p.evaluate(()=>{const a=document.querySelector('#uxlang');a.addEventListener('click',e=>e.preventDefault(),{once:true});a.click();return a.href});
  await p.evaluate(()=>location.hash='#v=map');await p.waitForTimeout(300);ok(reOther.test(await lang()),'language button links to the other version and keeps the map view');
  if(reEnglish){for(const v of ['map','find','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(200);const t=await p.evaluate(()=>document.querySelector('header').innerText+' '+document.querySelector(S.view=='map'?'.side':S.view=='find'?'#findIn':'#aboutIn').innerText);const m=t.match(reEnglish);ok(!m,'no English words left in the '+v+' view'+(m?': '+m[0]:''))}await p.evaluate(()=>setView('map'))}
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','iglesia');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}

async function madridCheck(b,base,url,reAll,reFilt,reMid,reRange,reOther,reEnglish){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','pov');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pov');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Usera');ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','pov');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'district card gives the middle district');
  ok(reRange.test(await text(p,'#card')),'district card gives the Gap Index rank range');
  ok(await p.evaluate(()=>!/\+34\s?[67]\d{2}|\b[67]\d{2}[\s.]?\d{3}[\s.]?\d{3}\b|\b[67]\d{2}\s\d{2}\s\d{2}\s\d{2}\b|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w])))),'no mobile number or e-mail address in the church data');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no address is shown for a church placed at its neighbourhood centre');
  ok(await p.evaluate(()=>!D.cong.some(c=>/\d\s*[ºª°]|\bpiso\b|\bizq|\bdcha\b|\bpuerta\b/i.test(c.a)&&!/local|nave|pol[ií]gono|oficina|entreplanta/i.test(c.a))),'no shown address looks like a flat (floor or door number)');
  ok(await p.evaluate(()=>!/jehov|latter|[uú]ltimos d[ií]as|nueva apost|new apostolic|christian science|ciencia cristiana|luz del mundo|pentecostal unida|ministerial de jesucristo|misionera mundial|reino de dios|ni cristo|palmar|kimbangu/i.test(D.cong.map(c=>c.n).join('|'))),'no non-mainstream group is listed');
  ok(reOther.test(await p.$eval('#langsw',a=>a.href)),'language button links to the other version');
  await p.evaluate(()=>location.hash='#v=map');await p.waitForTimeout(300);ok(/#/.test(await p.$eval('#langsw',a=>a.href)),'language button keeps the map view');
  if(reEnglish){for(const v of ['map','find','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(200);const t=await p.evaluate(()=>document.querySelector('header').innerText+' '+document.querySelector(S.view=='map'?'.side':S.view=='find'?'#findIn':'#aboutIn').innerText);ok(!reEnglish.test(t),'no leftover English on the Spanish '+v+' view'+(reEnglish.test(t)?': '+t.match(reEnglish)[0]:''))}await p.evaluate(()=>setView('map'))}
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','iglesia');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}
async function lisbonCheck(b,base,url,mun,reAll,reFilt,reMid,reRange,reOther,reEnglish){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','pov');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pov');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb',mun);ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','pov');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'district card gives the middle district');
  ok(reRange.test(await text(p,'#card')),'district card gives the Gap Index rank range');
  ok(await p.evaluate(()=>!/\+351\s?9|\b9[1236]\d[\s.]?\d{3}[\s.]?\d{3}\b|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w])))),'no Portuguese mobile number or e-mail address in the church data');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no address is shown for a church placed at its parish centre');
  ok(await p.evaluate(()=>!D.cong.some(c=>/\d\s*[ºª°]\s*(esq|dt|dir|andar|frente)|\br\/c\b|\bandar\b/i.test(c.a||''))),'no shown address looks like a flat (floor or side)');
  ok(await p.evaluate(()=>!/jeov|jehov|latter|[uú]ltimos dias|nova apost[oó]lica|new apostolic|christian science|ci[eê]ncia crist[aã]|tocois|toco[ií]sta|palmar|kimbangu|bah[aá]'?[ií]|cat[oó]lica apost[oó]lica brasileira/i.test(D.cong.map(c=>c.n).join('|'))),'no non-mainstream group is listed');
  ok(reOther.test(await p.$eval('#langsw',a=>a.href)),'language button links to the other version');
  await p.evaluate(()=>location.hash='#v=map');await p.waitForTimeout(300);ok(/#/.test(await p.$eval('#langsw',a=>a.href)),'language button keeps the map view');
  if(reEnglish){for(const v of ['map','find','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(200);const t=await p.evaluate(()=>document.querySelector('header').innerText+' '+document.querySelector(S.view=='map'?'.side':S.view=='find'?'#findIn':'#aboutIn').innerText);ok(!reEnglish.test(t),'no leftover English on the Spanish '+v+' view'+(reEnglish.test(t)?': '+t.match(reEnglish)[0]:''))}await p.evaluate(()=>setView('map'))}
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','iglesia');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}
async function buenosAiresCheck(b,base,url,mun,reAll,reFilt,reMid,reRange,reOther,reEnglish){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','pov');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pov');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb',mun);ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','pov');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'district card gives the middle district');
  ok(reRange.test(await text(p,'#card')),'district card gives the Gap Index rank range');
  ok(await p.evaluate(()=>!/\+54\s?9|\(?011\)?\s?15[\s-]?\d{4}|\b15[\s-]\d{4}[\s-]?\d{4}\b|\b11[\s-]?[2-9]\d{3}[\s-]?\d{4}\b|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w])))),'no Argentine mobile or phone number or e-mail address in the church data');
  ok(await p.evaluate(()=>D.cong.filter(c=>c.p=='area').every(c=>!c.a)),'no address is shown for a church placed at its parish centre');
  ok(await p.evaluate(()=>!D.cong.some(c=>/\d\s*[ºª°]\s*[A-Z]?\b|\bpiso\b|\bdepto\b|\bdpto\b|\bdepartamento\b/i.test(c.a||''))),'no shown address looks like a flat (floor or side)');
  ok(await p.evaluate(()=>!/jehov|latter|[uú]ltimos d[ií]as|nueva apost[oó]lica|new apostolic|christian science|ciencia cristiana|luz del mundo|pentecostal unida|escuela cient[ií]fica|basilio|umbanda|gauchito|san la muerte|palmar|kimbangu|bah[aá]'?[ií]/i.test(D.cong.map(c=>c.n).join('|'))),'no non-mainstream group is listed');
  ok(reOther.test(await p.$eval('#langsw',a=>a.href)),'language button links to the other version');
  await p.evaluate(()=>location.hash='#v=map');await p.waitForTimeout(300);ok(/#/.test(await p.$eval('#langsw',a=>a.href)),'language button keeps the map view');
  if(reEnglish){for(const v of ['map','find','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(200);const t=await p.evaluate(()=>document.querySelector('header').innerText+' '+document.querySelector(S.view=='map'?'.side':S.view=='find'?'#findIn':'#aboutIn').innerText);ok(!reEnglish.test(t),'no leftover English on the Spanish '+v+' view'+(reEnglish.test(t)?': '+t.match(reEnglish)[0]:''))}await p.evaluate(()=>setView('map'))}
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','iglesia');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}

async function milanCheck(b,base,url,reAll,reFilt,reMid,reRange,reOther,reEnglish){const {p,errs}=await open(b,base,url);
  ok((await p.$eval('#wm',s=>s.options[0].value))==='none','first measure choice is "No colour"');
  await setSel(p,'#wm2','pov');ok(await p.$('#wm2off')!==null,'legend names the second measure');
  await click(p,'#wm2off');ok((await p.$eval('#wm2',s=>s.value))==='','× in the legend removes the second measure');
  await setSel(p,'#wm2','pov');await click(p,'#wmoff');
  ok((await p.$eval('#wm',s=>s.value))==='none'&&(await p.$eval('#wm2',s=>s.value))==='','× turns colours off and clears the second measure');
  await setSel(p,'#wm','ch');await click(p,'.ramp button[data-c="3"]');
  ok((await p.$$eval('.ramp button',a=>a.map(x=>x.getAttribute('aria-pressed')).join())).split(',')[3]==='true','legend colour is pressed after a click');
  await click(p,'.ramp button[data-c="3"]');ok(!(await p.$$eval('.ramp button',a=>a.some(x=>x.getAttribute('aria-pressed')==='true'))),'second click clears the highlight');
  await setSel(p,'#fb','Municipio 4');ok(reAll.test(await text(p,'#wlegend')),'legend says church colours count all churches while filtered');
  await setSel(p,'#wm','pov');ok(reFilt.test(await text(p,'#wlegend')),'legend says area colours ignore filters');
  await p.evaluate(()=>{const n=NT.find(x=>x.res&&x.gr);openNta(n,n._l)});ok(reMid.test(await text(p,'#card .refline')),'district card gives the middle district');
  ok(reRange.test(await text(p,'#card')),'district card gives the Gap Index rank range');
  ok(await p.evaluate(()=>!/\+39\s?3\d{2}|\b3\d{2}[\s.]?\d{3}[\s.]?\d{3,4}\b|[\w.-]+@[\w-]+\.[a-z]{2,}/i.test(JSON.stringify(D.cong.map(c=>[c.n,c.a,c.dn,c.w])))),'no mobile number or e-mail address in the church data');
  ok(await p.evaluate(()=>!/jehov|geova|latter|ultimi giorni|neo.?apostolic|new apostolic|christian science|scienza cristiana|nel nome di ges|ministeriale di ges|pentecostale unita|unitariani|kimbangu/i.test(D.cong.map(c=>c.n).join('|'))),'no non-mainstream group is listed');
  ok(reOther.test(await p.$eval('#langsw',a=>a.href)),'language button links to the other version');
  await p.evaluate(()=>location.hash='#v=map');await p.waitForTimeout(300);ok(/#/.test(await p.$eval('#langsw',a=>a.href)),'language button keeps the map view');
  if(reEnglish){for(const v of ['map','find','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(200);const t=await p.evaluate(()=>document.querySelector('header').innerText+' '+document.querySelector(S.view=='map'?'.side':S.view=='find'?'#findIn':'#aboutIn').innerText);ok(!reEnglish.test(t),'no leftover English on the Italian '+v+' view'+(reEnglish.test(t)?': '+t.match(reEnglish)[0]:''))}await p.evaluate(()=>setView('map'))}
  await p.evaluate(()=>openCong(D.cong[0],true));await p.fill('#q','chiesa');await p.waitForTimeout(1800);
  await click(p,'#uxcopy');const [d]=await Promise.all([p.waitForEvent('download',{timeout:8000}).catch(()=>null),click(p,'#bexp')]);ok(!!d,'Export image downloads a picture');
  return {p,errs}}

(async()=>{const s=await serve(),base='http://127.0.0.1:'+s.address().port,b=await chromium.launch();
 for(const [city,run] of Object.entries(CITIES)){if(process.env.ONLY&&!process.env.ONLY.split(',').includes(city))continue;console.log(city);
  try{const {p,errs}=await run(b,base);const ev=await events(p);
   for(const e of ['search','select_content','export_image','share'])ok(ev.includes(e),'usage event "'+e+'" is sent');
   ok(!errs.length,'no JavaScript error'+(errs.length?': '+errs[0]:''));await p.close()}
  catch(e){ok(false,city+' check stopped: '+e.message.split('\n')[0])}}
 await b.close();s.close();console.log(fails?fails+' FAILED':'PASS parity_check: New York, Singapore, Bogotá (English and Spanish), Santiago (English and Spanish), Seoul (Korean and English), Sydney, Toronto, Dublin, Auckland, Paris, Grand Genève (English and French), Amsterdam (English and Dutch), Brussels (English, French and Dutch), Luxembourg (English and French), Madrid (English and Spanish), Milan (English and Italian), Mexico City (English and Spanish), Lisbon (English and Portuguese), Buenos Aires (English and Spanish), Tokyo, Shenzhen');process.exit(fails?1:0)})();
