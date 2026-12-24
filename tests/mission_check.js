// Checks the mission-reader additions made by tools/mission_fix.py (24 Dec 2026) on every page that has them:
//   1. the city summary line is above the yellow notice and has no JavaScript error on the way;
//   2. its totals equal an independent sum of the page's own area data (residents x share beyond a
//      15-minute walk), and, where the page has its own city-wide access figure (D.acc), the share
//      agrees with it to within 1 point;
//   3. maps that show only public church buildings (coverage "public") use the public-buildings wording,
//      and no summary mentions numbers of Christians;
//   4. opening the area with most people beyond a walk shows the people line with rank 1;
//   0. every template page with a 15-minute walk measure has the block (a rebuilt page can lose it);
//   5. typing an area's name in the search offers that area, and choosing it opens its card;
//   6. the "Use this map" row: its data link points to a page that exists; on public-buildings maps it has
//      no prayer sheet and no form; elsewhere the prayer sheet opens, lists the rank-1 area first, repeats
//      the summary figures, names no Christians and closes again.
// Requests to other sites are blocked, so the result does not depend on the network.
// Run from the repository root:  node tests/mission_check.js [city ...]   (needs: npm i --no-save playwright@1)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..');
const TYPES={html:'text/html; charset=utf-8',js:'text/javascript',css:'text/css',json:'application/json',svg:'image/svg+xml',png:'image/png',jpg:'image/jpeg',webp:'image/webp',txt:'text/plain'};
const serve=()=>new Promise(res=>{const s=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'content-type':TYPES[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1',()=>res(s))});
let fails=0;const ok=(c,m)=>{if(!c){console.log('  FAIL '+m);fails++}return c};
const cov=JSON.parse(fs.readFileSync(path.join(ROOT,'tools/home_cities.json'),'utf8'));
const only=process.argv.slice(2);
const pages=[];
for(const d of fs.readdirSync(ROOT)){if(only.length&&!only.includes(d))continue;
 for(const sub of ['',...(fs.existsSync(path.join(ROOT,d))&&fs.statSync(path.join(ROOT,d)).isDirectory()?fs.readdirSync(path.join(ROOT,d)):[])]){
  const f=path.join(ROOT,d,sub,'index.html');if(!fs.existsSync(f))continue;
  const h=fs.readFileSync(f,'utf8'),rel=(d+'/'+sub).replace(/\/$/,'');
  if(h.includes('id="missionfix-js"'))pages.push([d,rel]);
  else{const m=h.match(/\bbeyond\s*:\s*\[\s*["']([^"']*)/);ok(!(h.includes('function openNta(')&&m&&m[1].includes('15')),rel+': template page with a 15-minute walk measure lacks the block; run python3 tools/mission_fix.py '+rel+'/index.html')}}}

function independent(html){const m=html.match(/const D=(\{[\s\S]*?\});\s*\n/);if(!m)return null;let D;try{D=JSON.parse(m[1])}catch(e){return null}
 let pop=0,bey=0;for(const x of D.nta.features){const mm=x.properties.m||{};if(!mm.pop||!mm.beyond||mm.pop[0]==null||mm.beyond[0]==null)continue;pop+=mm.pop[0];bey+=mm.pop[0]*mm.beyond[0]/100}
 const acc=D.acc&&(D.acc['1200']||D.acc[1200]);return {pop,bey,acc:acc&&acc.beyond!=null?acc.beyond:null}}

(async()=>{const srv=await serve(),base='http://127.0.0.1:'+srv.address().port;const b=await chromium.launch();
 for(const [city,rel] of pages){const dj=path.join(ROOT,rel,'d.js'),html=fs.readFileSync(path.join(ROOT,rel,'index.html'),'utf8')+(fs.existsSync(dj)?'\n'+fs.readFileSync(dj,'utf8'):'');  // maps with their data in d.js are checked too
  const p=await b.newPage({viewport:{width:1366,height:860}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  await p.goto(base+'/'+rel+'/',{waitUntil:'load'});await p.waitForTimeout(1500);
  const r=await p.evaluate(()=>{const s=document.querySelector('.mf-sum'),n=document.querySelector('.notice');
   return {mf:window.__missionfix||null,sum:s?s.textContent:'',above:!!(s&&n&&s.nextElementSibling===n)}});
  let good=ok(r.mf&&r.sum&&r.above,rel+': summary line above the notice');
  const ind=independent(html);
  if(r.mf&&ind){good=ok(Math.abs(r.mf.pop-ind.pop)<1&&Math.abs(r.mf.beyond-ind.bey)<1,rel+': totals match the area data ('+Math.round(r.mf.beyond)+' vs '+Math.round(ind.bey)+')')&&good;
   if(ind.acc!=null)good=ok(Math.abs(100*r.mf.beyond/r.mf.pop-ind.acc)<=1,rel+': share '+(100*r.mf.beyond/r.mf.pop).toFixed(1)+'% vs page access figure '+ind.acc.toFixed(1)+'%')&&good}
  const pub=(cov[city]||{}).coverage==='public';
  if(pub)good=ok(/public|publi|públic|عام|ציבור|ሕዝብ|สาธารณะ|公開|öffentlich|открыт|відкрит|δημόσια|nyilvános|offentlig|julkis|veřejn|publiczn|umma/i.test(r.sum),rel+': public-buildings wording on a public-buildings map')&&good;
  good=ok(!/christian|chrétien|cristian|christen|krześcij|xристиан|христиан|مسيحي|נוצר|基督徒/i.test(r.sum),rel+': summary mentions no Christians')&&good;
  if(r.mf&&r.mf.top.length){const top=r.mf.top[0][0];
   const card=await p.evaluate(name=>{let lay=null;map.eachLayer(l=>{if(l.feature&&l.feature.properties&&l.feature.properties.n===name&&l.feature.properties.__mfr===1)lay=l});if(!lay)return 'no layer';openNta(lay.feature.properties,lay);const e=document.querySelector('#card .mf-line');return e?e.textContent:''},top);
   good=ok(card&&card!=='no layer'&&/\b1\b|1\./.test(card),rel+': area card for '+top+' shows the people line with rank 1 ('+card.slice(0,80)+')')&&good;
   await p.evaluate(()=>{const c=document.getElementById('card');if(c)c.hidden=true});
   const q=top.length>=3?top:null;
   if(q){await p.fill('#q',q);await p.waitForTimeout(300);
    const chips=await p.$$eval('.mf-areas button',a=>a.map(x=>x.textContent));
    good=ok(chips.some(c=>c.startsWith(top)),rel+': search "'+q+'" offers '+top)&&good;
    if(chips.some(c=>c.startsWith(top))){await p.evaluate(t=>{[...document.querySelectorAll('.mf-areas button')].find(x=>x.textContent.startsWith(t)).click()},top);await p.waitForTimeout(300);
     const h=await p.evaluate(()=>{const c=document.getElementById('card');return c&&!c.hidden?(c.querySelector('h2')||{}).textContent:''});
     good=ok(h&&h.includes(top),rel+': choosing it opens its card')&&good}}}
  const use=await p.evaluate(()=>{const u=document.querySelector('.mf-use');if(!u)return null;return {pray:!!u.querySelector('button'),links:[...u.querySelectorAll('a')].map(a=>a.getAttribute('href'))}});
  good=ok(use,rel+': "Use this map" row present')&&good;
  if(use){for(const h of use.links.filter(h=>h.startsWith('/')))good=ok(fs.existsSync(path.join(ROOT,h,'index.html')),rel+': data link '+h+' exists')&&good;
   if(pub)good=ok(!use.pray&&!use.links.some(h=>/docs\.google/.test(h)),rel+': no prayer sheet or form on a public-buildings map')&&good;
   else{good=ok(use.pray,rel+': prayer sheet button')&&good;
    if(use.pray){await p.click('.mf-use button');await p.waitForTimeout(200);
     const sh=await p.evaluate(()=>{const d=document.getElementById('mf-sheet');if(!d)return null;const ols=[...d.querySelectorAll('ol')];return {open:d.open,first:(d.querySelector('ol li')||{}).textContent||'',text:d.textContent,lists:ols.map(o=>[...o.querySelectorAll('li')].map(l=>l.textContent)),how:d.querySelectorAll('.mf-how').length,note:(d.querySelector('.mf-note')||{}).textContent||''}});
     good=ok(sh&&sh.open,rel+': prayer sheet opens')&&good;
     if(sh&&r.mf&&r.mf.top.length){good=ok(sh.first.startsWith(r.mf.top[0][0]),rel+': sheet lists '+r.mf.top[0][0]+' first ('+sh.first.slice(0,60)+')')&&good;
      good=ok(sh.text.includes(r.sum.split(/(?<=[.。])\s/)[0].slice(0,30)),rel+': sheet repeats the summary')&&good;
      // 24 Dec 2026 content review: every line on both lists gives a number of people, each list says how
      // it is ranked, and the sheet carries the date of its figures.
      good=ok(sh.lists.every(l=>l.every(x=>/\d/.test(x))),rel+': every area on the sheet has a number of people')&&good;
      good=ok(sh.how===sh.lists.length,rel+': each list says how it is ranked ('+sh.how+'/'+sh.lists.length+')')&&good;
      good=ok(/(20|25)\d\d/.test(sh.note),rel+': sheet note carries the date of the figures (Thai pages use the Buddhist year)')&&good;
      good=ok(!/christian|chrétien|cristian|christen|krześcij|христиан|مسيحي|נוצר|基督徒/i.test(sh.text),rel+': sheet names no Christians')&&good;
      await p.evaluate(()=>[...document.querySelectorAll('#mf-sheet .mf-btns button')].pop().click());await p.waitForTimeout(100);
      good=ok(await p.evaluate(()=>!document.getElementById('mf-sheet')),rel+': sheet closes')&&good}}}}
  good=ok(!errs.length,rel+': no JavaScript error '+errs.join(' | '))&&good;
  console.log((good?'  ok   ':'  --   ')+rel+'  '+r.sum.slice(0,140));
  await p.close()}
 await b.close();srv.close();console.log(pages.length+' pages, '+fails+' failures');process.exit(fails?1:0)})();
