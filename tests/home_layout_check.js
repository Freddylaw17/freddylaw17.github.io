// Home page layout budget on phones (UI/UX review 24 Dec 2026, README "Home page cards").
// Serves the repository on a local port and, at 360 x 740 and 390 x 844 (phone, touch), fails if:
//   - the first city card starts lower than 900 px (the cards must come right after the search);
//   - a compact card is taller than 120 px (the compact list is the phone default);
//   - the page is wider than the screen, or the world map does not start closed (Freddy 24 Dec 2026);
//   - after typing a search ("brazil") the first result is not fully on the screen, or Enter does not
//     move focus to it;
//   - a tap 3 px away from an isolated world-map dot (no other dot within 18 px) does not reach that dot's card, or a tap on a
//     cluster of dots does not offer a list of the nearby cities with buttons at least 44 px tall.
// Font fallbacks: the page is drawn with web fonts blocked, so the system font decides the widths
// (the CI runner's DejaVu Sans is wider than DM Sans, the worst case).
// Run from the repository root:  node tests/home_layout_check.js   (needs: npm i --no-save playwright@1)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..');
const TYPES={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.json':'application/json','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.ico':'image/x-icon'};
const LIMITS={firstCard:900,compactCard:120,pick:44};
let fails=0;const ok=(c,m)=>{console.log((c?'  ok   ':'  FAIL ')+m);if(!c)fails++};

const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'content-type':TYPES[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});

srv.listen(0,async()=>{
 const url=`http://localhost:${srv.address().port}/`;
 const b=await chromium.launch();
 try{
  for(const [w,h] of [[360,740],[390,844]]){
   console.log(`${w} x ${h}`);
   const c=await b.newContext({viewport:{width:w,height:h},isMobile:true,hasTouch:true});
   const p=await c.newPage();
   await p.route('**/*',r=>/^https?:\/\/localhost/.test(r.request().url())?r.continue():r.abort());
   await p.goto(url,{waitUntil:'load'});await p.waitForTimeout(300);
   const m=await p.evaluate(()=>{const cards=[...document.querySelectorAll('.grid a.card')];
    return {compact:document.querySelector('.grid').classList.contains('compact'),first:Math.round(cards[0].getBoundingClientRect().top+scrollY),
     tallest:Math.round(Math.max(...cards.map(e=>e.getBoundingClientRect().height))),sw:document.documentElement.scrollWidth}});
   ok(m.compact,'compact list is the phone default');
   ok(m.first<=LIMITS.firstCard,`first city card starts at ${m.first} px (limit ${LIMITS.firstCard})`);
   ok(m.tallest<=LIMITS.compactCard,`tallest compact card ${m.tallest} px (limit ${LIMITS.compactCard})`);
   ok(m.sw<=w,`page width ${m.sw} px`);
   ok(await p.evaluate(()=>!document.getElementById('wbox').open),'the world map starts closed on a phone');
   await p.click('#wbox > summary');

   // search
   await p.fill('#q','brazil');await p.waitForTimeout(200);
   const s=await p.evaluate(()=>{const e=[...document.querySelectorAll('.grid a.card')].find(c=>!c.hidden);if(!e)return null;const r=e.getBoundingClientRect();return {id:e.id,top:Math.round(r.top),bottom:Math.round(r.bottom)}});
   ok(s&&s.bottom<=h&&s.top>=0,`search result on screen without scrolling (${s?s.top+'-'+s.bottom:'none'} px, screen ${h})`);
   await p.press('#q','Enter');await p.waitForTimeout(800);
   ok(await p.evaluate(id=>document.activeElement.id===id,s&&s.id),'Enter moves focus to the first result');
   await p.fill('#q','');await p.waitForTimeout(200);

   // world map: nearest dot and city picker
   const dot=async city=>{await p.evaluate(()=>document.getElementById('world').scrollIntoView());await p.waitForTimeout(150);
    return p.evaluate(city=>{const r=document.querySelector(`#world a[data-city="${city}"] circle`).getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]},city)};
   const alone=await p.evaluate(()=>{const ds=[...document.querySelectorAll('#world a[data-city]')].map(a=>{const r=a.querySelector('circle').getBoundingClientRect();return [a.dataset.city,r.left+r.width/2,r.top+r.height/2]});
    const far=ds.filter(d=>ds.every(e=>e===d||Math.hypot(e[1]-d[1],e[2]-d[2])>=18));return far.length?far[0][0]:null});
   ok(!!alone,'the world map has a dot with no other dot within 18 px');
   if(alone){const [x,y]=await dot(alone);await p.touchscreen.tap(x-2,y+2);await p.waitForTimeout(800);
    ok(await p.evaluate(id=>document.activeElement.id===id,'c-'+alone),`a tap 3 px from the ${alone} dot opens its card`)}
   const [x,y]=await dot('brussels');await p.touchscreen.tap(x,y);await p.waitForTimeout(300);
   const k=await p.evaluate(()=>{const e=document.querySelector('.wpick');return e&&!e.hidden?[...e.querySelectorAll('button')].map(b=>Math.round(b.getBoundingClientRect().height)):null});
   ok(k&&k.length>2,`a tap on the European cluster offers a list of cities (${k?k.length-1:0} cities)`);
   ok(k&&Math.min(...k)>=LIMITS.pick,`list buttons at least ${LIMITS.pick} px tall`);
   if(k){await p.click('.wpick button');await p.waitForTimeout(800);
    ok(await p.evaluate(()=>/^c-/.test(document.activeElement.id)&&document.querySelector('.wpick').hidden),'choosing a city opens its card and closes the list')}
   await c.close();
  }
 }finally{await b.close();srv.close()}
 console.log(fails?`${fails} check(s) failed`:'home layout: all checks passed');
 process.exit(fails?1:0);
});
