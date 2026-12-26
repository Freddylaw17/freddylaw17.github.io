#!/usr/bin/env node
/* Phone layout and accessibility check (added 24 Dec 2026, same rules as the city maps in Freddylaw17/freddylaw17.github.io).
   Serves this repository at /PREFIX/ as churchmaps.org does, opens the map in a headless browser and fails if:
   - on a 360 or 390 px phone the page is laid out wider than the screen or scrolls sideways;
   - a visible button in the header, tab bar or on the map has its text cut off, or sits off screen;
   - there is no visible "ChurchMaps" link back to the home page (/);
   - axe-core finds any WCAG 2.0/2.1/2.2 A or AA problem, on a phone (390 px) or a laptop (1366 px);
   - the Google Fonts stylesheet blocks the first paint.
   Web fonts and other sites are blocked, and the page is tested with a wide fallback font (DejaVu Sans, the worst case on a phone).
   Run from the repository root:  node tests/phone_a11y_check.js   (needs: npm i --no-save playwright axe-core) */
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'..'),PREFIX='/'+(process.env.CM_PREFIX||path.basename(ROOT)).replace(/[^a-z]/g,'')+'/';
const AXE=fs.readFileSync(require.resolve('axe-core/axe.min.js'),'utf8');
const T={html:'text/html; charset=utf-8',js:'text/javascript',css:'text/css',json:'application/json',svg:'image/svg+xml',png:'image/png',webp:'image/webp',jpg:'image/jpeg',geojson:'application/json',txt:'text/plain'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);
  if(!p.startsWith(PREFIX)){r.writeHead(404);return r.end()}p=p.slice(PREFIX.length-1);if(p.endsWith('/'))p+='index.html';
  const f=path.join(ROOT,p);if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
  r.writeHead(200,{'content-type':T[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
let fails=0;const bad=m=>{fails++;console.log('FAIL '+m)};
const html=fs.readFileSync(path.join(ROOT,'index.html'),'utf8');
if(/<link rel="stylesheet" href="https:\/\/fonts\.googleapis\.com/.test(html.replace(/<noscript>[\s\S]*?<\/noscript>/g,'')))bad('index.html: Google Fonts stylesheet blocks the first paint (load it with rel="preload" as="style" onload)');
srv.listen(0,'127.0.0.1',async()=>{const base='http://127.0.0.1:'+srv.address().port,b=await chromium.launch();
  for(const [name,vp,mob] of [['phone 360',{width:360,height:740},1],['phone 390',{width:390,height:844},1],['laptop 1366',{width:1366,height:768},0]]){
    const ctx=await b.newContext({viewport:vp,isMobile:!!mob,hasTouch:!!mob,deviceScaleFactor:1});const p=await ctx.newPage();const errs=[];
    p.on('pageerror',e=>errs.push(e.message.split('\n')[0]));
    await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
    const tag=PREFIX+' '+name+':';
    // phones differ and web fonts are blocked here, so test with a wide fallback font (worst case), as the city maps do
    await p.addInitScript(()=>document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='body,button,input,select{font-family:"DejaVu Sans",Verdana,sans-serif!important}';document.head.appendChild(s)}));
    try{
      await p.goto(base+PREFIX,{waitUntil:'load',timeout:90000});await p.waitForTimeout(1500);
      errs.forEach(e=>bad(tag+' JavaScript error: '+e));
      const o=await p.evaluate(mob=>{const W=innerWidth,o=[];
        const vis=e=>{const s=getComputedStyle(e),q=e.getBoundingClientRect();return s.display!=='none'&&s.visibility!=='hidden'&&q.width>0&&q.height>0&&q.bottom>0&&q.top<innerHeight};
        const nm=e=>(e.id?'#'+e.id+' ':'')+(e.textContent||'').trim().replace(/\s+/g,' ').slice(0,30);
        if(mob){if(W>screen.width)o.push('page laid out '+W+' px wide on a '+screen.width+' px phone');
          if(document.documentElement.scrollWidth>W+1)o.push('page scrolls sideways ('+document.documentElement.scrollWidth+' px)')}
        const ctl=[...document.querySelectorAll('header button,header a,.views button,.uxtabs button,.b10bar button,.uxpills button,.mapbtns button,.dotsnow,#dotsnow,.leaflet-control-zoom a')].filter(vis);
        for(const e of ctl){const q=e.getBoundingClientRect();if(q.right>W+1||q.left<-1)o.push('control off screen: '+nm(e));
          const s=getComputedStyle(e);if(parseFloat(s.fontSize)>0&&(e.scrollWidth>e.clientWidth+1))o.push('button text cut off: '+nm(e))}
        if(![...document.querySelectorAll('a[href="/"],a[href="https://churchmaps.org/"]')].some(vis))o.push('no visible "ChurchMaps" link to the home page');
        return o},!!mob);
      o.forEach(x=>bad(tag+' '+x));
      if(name!=='phone 360'){await p.addScriptTag({content:AXE});
        const v=await p.evaluate(async()=>(await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations
          .map(v=>v.id+' ['+v.impact+'] x'+v.nodes.length+' e.g. '+v.nodes[0].target.join(' ')));
        v.forEach(x=>bad(tag+' axe '+x))}
    }catch(e){bad(tag+' '+e.message.split('\n')[0])}
    await ctx.close()}
  await b.close();srv.close();
  console.log(fails?`FAIL phone_a11y_check: ${fails} problem(s)`:`PASS phone_a11y_check: ${PREFIX} at 360, 390 and 1366 px, axe WCAG 2.2 AA 0 problems`);process.exit(fails?1:0)});
