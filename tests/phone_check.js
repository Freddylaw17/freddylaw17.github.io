// Phone layout check for every map on the home page (rule set 23 Dec 2026, README "Phone layout").
// For each map page and each of its language versions, at 360 x 740 and 390 x 844 (phone, touch):
//   - the page is laid out at the phone's width (nothing pushes it wider, so it never looks zoomed out);
//   - header buttons stay inside the screen, view tabs are not cut, the "Version" badge is on one line;
//   - map buttons stay inside the map, never under the +/- zoom control, never on top of each other;
//   - the open legend never covers the map buttons;
//   - the "Zoom in to see church points" pill fits the screen.
// Pages built on the city template (they have .mapbtns) must also carry the phone fix block
// (<style id="phonefix"> and <script id="phonefix-js">) added by phone_fix.py; see README.
// Run from the repository root:  node tests/phone_check.js [city ...]   (needs: npm i --no-save playwright@1)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..');
const TYPES={html:'text/html; charset=utf-8',js:'text/javascript',css:'text/css',json:'application/json',png:'image/png',jpg:'image/jpeg',csv:'text/csv',geojson:'application/json',svg:'image/svg+xml'};
const SIZES=[[360,740],[390,844]];
// The block each template page must carry = what tools/phone_fix.py writes today (so an old copy fails too).
const FIX=fs.readFileSync(path.join(ROOT,'tools','phone_fix.py'),'utf8');
const BLOCKS=['CSS','JS'].map(k=>(FIX.match(new RegExp(k+' = r"""([\\s\\S]*?)"""'))||[])[1]);
let fails=0;const ok=(c,m)=>{if(!c){console.log('  FAIL '+m);fails++}};

// Maps = home-page links to folders of this repository; language versions = their hreflang alternates.
function pages(only){
  const home=fs.readFileSync(path.join(ROOT,'index.html'),'utf8');
  const cities=[...new Set([...home.matchAll(/href="\/([a-z0-9-]+)\/"/g)].map(m=>m[1]))]
    .filter(c=>fs.existsSync(path.join(ROOT,c,'index.html'))&&c!=='research')
    .filter(c=>!only.length||only.includes(c));
  const out=[];
  for(const c of cities){
    out.push('/'+c+'/');
    const s=fs.readFileSync(path.join(ROOT,c,'index.html'),'utf8');
    for(const m of s.matchAll(/<link[^>]+hreflang="([^"]+)"[^>]*>/g)){
      const h=(m[0].match(/href="([^"]+)"/)||[])[1]||'';const p=h.replace(/^https?:\/\/[^/]+/,'');
      if(m[1]!=='x-default'&&p.startsWith('/'+c+'/')&&p!=='/'+c+'/'&&fs.existsSync(path.join(ROOT,p,'index.html')))out.push(p);
    }
  }
  return [...new Set(out)];
}

const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'content-type':TYPES[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});

function staticCheck(pg){
  const s=fs.readFileSync(path.join(ROOT,pg,'index.html'),'utf8');
  if(!/class="mapbtns"/.test(s))return;
  BLOCKS.forEach((blk,i)=>ok(blk&&s.includes(blk),pg+': '+(i?'script':'style')+' block from tools/phone_fix.py missing or out of date (run: python3 tools/phone_fix.py '+pg.slice(1)+'index.html)'));
  // web fonts must not block the first paint (5-6 s of blank page on a slow phone before 24 Dec 2026)
  ok(!/<link rel="stylesheet" href="https:\/\/fonts\.googleapis\.com/.test(s.replace(/<noscript>[\s\S]*?<\/noscript>/g,'')),pg+': Google Fonts stylesheet blocks the first paint (run: python3 tools/perf_fix.py '+pg.slice(1)+'index.html)');
}

async function check(b,base,pg,[w,h]){
  const tag=pg+' @'+w+'px:';
  const ctx=await b.newContext({viewport:{width:w,height:h},isMobile:true,hasTouch:true,deviceScaleFactor:1});
  const p=await ctx.newPage();
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  // Web fonts are blocked here and phones differ, so test with a wide fallback font (worst case).
  await p.addInitScript(()=>document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='body,button,input,select{font-family:"DejaVu Sans",Verdana,sans-serif!important}';document.head.appendChild(s)}));
  try{
    await p.goto(base+pg,{waitUntil:'load',timeout:60000});await p.waitForTimeout(1500);
    const r=await p.evaluate(()=>{
      const W=innerWidth,o=[],vis=e=>{if(!e)return false;const s=getComputedStyle(e),q=e.getBoundingClientRect();return s.display!=='none'&&s.visibility!=='hidden'&&q.width>0&&q.height>0};
      const nm=e=>(e.id?'#'+e.id+' ':'')+(e.textContent||'').trim().replace(/\s+/g,' ').slice(0,24);
      const ov=(a,b)=>a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1;
      if(W!==window.screen.width&&W>window.screen.width)o.push('page laid out '+W+' px wide on a '+screen.width+' px phone');
      if(document.documentElement.scrollWidth>W+1)o.push('page scrolls sideways ('+document.documentElement.scrollWidth+' px)');
      for(const e of document.querySelectorAll('.topbar button,.topbar a,.uxhdr button,.uxhdr a'))if(vis(e)){const q=e.getBoundingClientRect();if(q.right>W+1||q.left<-1)o.push('header control off screen: '+nm(e))}
      for(const e of document.querySelectorAll('.views button'))if(vis(e)&&e.scrollWidth>e.clientWidth+1)o.push('view tab text cut: '+nm(e));
      const pv=document.querySelector('.title .pv');if(vis(pv)&&pv.getClientRects().length>1)o.push('"Version" badge breaks over two lines');
      const mo=document.querySelector('.notice .pf-more'),lg=(document.documentElement.lang||'en').slice(0,2).toLowerCase();
      if(lg!=='en'&&vis(mo)&&/^(More|Less)$/.test(mo.textContent.trim()))o.push('notice "'+mo.textContent.trim()+'" button not in the page language ('+lg+'): add it to L in tools/phone_fix.py');
      const zh=document.getElementById('zoomhint');if(vis(zh)){const q=zh.getBoundingClientRect();if(q.left<-1||q.right>W+1)o.push('zoom hint wider than the screen')}
      // 15. reading text at least 12 px (view tabs may shrink to 11 px to fit, item 10; map credits 11 px; icon-only buttons are 0 px)
      if(document.getElementById('phonefix'))for(const e of document.querySelectorAll('#list .rowb *,#card *,.title .pv,.leaflet-control-attribution')){if(!vis(e)||![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))continue;
        const f=parseFloat(getComputedStyle(e).fontSize),min=e.closest('.leaflet-control-attribution')?11:12;if(f>0&&f<min-0.01){o.push('text under '+min+' px ('+f+' px): '+nm(e));break}}
      const main=document.querySelector('.main'),mb=[...document.querySelectorAll('.mapbtns .pill,.mapbtns button')].filter(vis);
      // Hong Kong has .mapbtns too but its own phone layout, home link and check (hk/tests/phone_a11y_check.js); the general checks above still apply to it.
      const template=!!document.querySelector('.mapbtns')&&!location.pathname.startsWith('/hk/');
      if(template&&(!document.getElementById('phonefix')||!document.getElementById('phonefix-js')))o.push('phone fix block missing (run phone_fix.py)');
      if(main&&mb.length){const M=main.getBoundingClientRect(),z=document.querySelector('.leaflet-control-zoom'),Z=vis(z)?z.getBoundingClientRect():null;
        mb.forEach((e,i)=>{const q=e.getBoundingClientRect();
          if(q.right>M.right+1||q.left<M.left-1)o.push('map button outside the map: '+nm(e));
          if(Z&&ov(q,Z))o.push('map button under the zoom control: '+nm(e));
          if(e.scrollWidth>e.clientWidth+1)o.push('map button text cut: '+nm(e));
          mb.slice(i+1).forEach(f=>{if(ov(q,f.getBoundingClientRect()))o.push('map buttons overlap: '+nm(e)+' / '+nm(f))})});}
      return {o,template};
    });
    r.o.forEach(x=>ok(false,tag+' '+x));
    if(r.template){
      // the colours are explained while the full legend is closed, and there is a link home
      const m=await p.evaluate(()=>{const L=document.querySelector('.wlegend'),ramp=L&&L.querySelectorAll('.ramp > *').length>1,mi=document.querySelector('.pf-mini');
        const o=[];if(!document.querySelector('.topbar a.pf-home[href="/"]'))o.push('no "ChurchMaps" home link in the header');
        if(L&&L.hidden&&ramp&&!(mi&&!mi.hidden&&mi.getBoundingClientRect().height>0))o.push('legend closed and no small legend on the map');return o});
      m.forEach(x=>ok(false,tag+' '+x));
      const opened=await p.evaluate(()=>{const L=document.querySelector('.wlegend'),b=document.getElementById('blegend');
        const shown=L&&getComputedStyle(L).display!=='none'&&L.getBoundingClientRect().height>0;if(!shown&&b){b.click();return 'clicked'}return shown?'open':'none'});
      if(opened!=='none'){await p.waitForTimeout(400);
        const c=await p.evaluate(()=>{const L=document.querySelector('.wlegend');if(!L||getComputedStyle(L).display==='none'||!L.getBoundingClientRect().height)return [];
          const q=L.getBoundingClientRect(),o=[];for(const b of document.querySelectorAll('.mapbtns .pill,.mapbtns button')){const r=b.getBoundingClientRect();if(r.width&&q.left<r.right-1&&r.left<q.right-1&&q.top<r.bottom-1&&r.top<q.bottom-1)o.push('open legend covers the "'+b.textContent.trim().slice(0,20)+'" button')}return o});
        c.forEach(x=>ok(false,tag+' '+x));}
      // choosing a church in the list must show its card on screen
      const row=await p.evaluate(()=>{const r=document.querySelector('#list .rowb');if(!r)return false;r.scrollIntoView({block:'center'});return true});
      if(row){await p.waitForTimeout(300);await p.locator('#list .rowb').first().tap({timeout:5000}).catch(()=>{});await p.waitForTimeout(1200);
        const seen=await p.evaluate(()=>{const c=document.getElementById('card');if(!c||!c.innerHTML.trim())return 'no card opened';const q=c.getBoundingClientRect();
          return q.height&&q.top>=-2&&q.top<innerHeight-60?'':'card opened off screen (top '+Math.round(q.top)+' px)'});
        if(seen)ok(false,tag+' list choice: '+seen);}
    }
  }catch(e){ok(false,tag+' '+e.message.split('\n')[0])}
  await ctx.close();
}

srv.listen(0,'127.0.0.1',async()=>{const base='http://127.0.0.1:'+srv.address().port,b=await chromium.launch();
  const list=pages(process.argv.slice(2));ok(BLOCKS.every(Boolean),'tools/phone_fix.py: CSS and JS blocks found');list.forEach(staticCheck);const jobs=[];for(const pg of list)for(const s of SIZES)jobs.push([pg,s]);
  let i=0;const worker=async()=>{while(i<jobs.length){const [pg,s]=jobs[i++];await check(b,base,pg,s)}};
  await Promise.all([worker(),worker(),worker(),worker()]);
  await b.close();srv.close();
  console.log(fails?`FAIL phone_check: ${fails} problem(s) on ${list.length} pages`:`PASS phone_check: ${list.length} map pages (${list.join(' ')}) at ${SIZES.map(s=>s[0]).join(' and ')} px`);
  process.exit(fails?1:0)});
