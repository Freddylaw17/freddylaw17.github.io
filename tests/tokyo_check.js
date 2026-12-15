// Layout, overlap, tap-size and loading checks for the Tokyo map.
// Run from the repository root:  node tests/tokyo_check.js   (BASE=https://churchmaps.org to test the live site)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..'),PORT=8791;let BASE=process.env.BASE,server;
const types={html:'text/html',js:'text/javascript',css:'text/css',json:'application/json',svg:'image/svg+xml',png:'image/png',xml:'application/xml',txt:'text/plain'};
function serve(){server=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'content-type':types[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(PORT);BASE='http://localhost:'+PORT}
const SIZES=[[1920,950],[1536,650],[1450,640],[1366,768],[1280,600],[1024,560],[900,600],[768,1024],[390,844],[360,640]];
let fail=0;const ok=(c,m)=>{if(!c){fail++;console.log('FAIL '+m)}return c};
(async()=>{if(!BASE)serve();const host=new URL(BASE).host;const b=await chromium.launch();
const D=JSON.parse(fs.readFileSync(path.join(ROOT,'tokyo/tokyo.json')));const pick=D.churches.find(c=>D.services.some(s=>s.church_id===c.id)).id,reg=D.churches.find(c=>c.source==='legal').id;
for(const [w,h] of SIZES){const tag=w+'x'+h;
 const ctx=await b.newContext({viewport:{width:w,height:h},hasTouch:w<800});const p=await ctx.newPage();const errs=[],reqs=[];
 p.on('pageerror',e=>errs.push(e.message));p.on('request',r=>reqs.push(r.url()));
 await p.route('**/*',r=>new URL(r.request().url()).host===host?r.continue():r.abort());
 await p.goto(BASE+'/tokyo/',{waitUntil:'networkidle'});
 ok(!reqs.some(u=>u.includes('context.json')),tag+' road and park base map is not downloaded at first load');
 // 1 fit: no sideways scroll, controls inside the window and not covered
 const fit=await p.evaluate(()=>{const out={scroll:document.documentElement.scrollWidth-innerWidth,off:[],covered:[],small:[]};
  for(const e of document.querySelectorAll('button,select,input,a')){const r=e.getBoundingClientRect();if(!r.width||!r.height||getComputedStyle(e).visibility==='hidden')continue;
   const name=(e.id||e.dataset.act||e.className||e.tagName)+':'+(e.textContent||'').trim().slice(0,18);
   const inMap=e.closest('#map,#head,#tabs');
   if(inMap&&(r.left<-1||r.right>innerWidth+1||r.top<-1||(r.bottom>innerHeight+1&&e.closest('#map,#head'))))out.off.push(name);
   if(inMap&&r.top>=0&&r.bottom<=innerHeight){const t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);if(t&&!e.contains(t)&&!t.contains(e)&&!(e.labels&&[...e.labels].some(l=>l.contains(t))))out.covered.push(name)}
   const inline=e.tagName==='A'&&getComputedStyle(e).display==='inline';
   if(!inline&&e.type!=='checkbox'&&e.type!=='radio'&&(r.width<32||r.height<32))out.small.push(name+' '+Math.round(r.width)+'x'+Math.round(r.height))}
  return out});
 ok(fit.scroll<=0,tag+' sideways scroll '+fit.scroll);ok(!fit.off.length,tag+' controls outside window: '+fit.off.join(' | '));
 ok(!fit.covered.length,tag+' controls covered: '+fit.covered.join(' | '));ok(!fit.small.length,tag+' controls under 32px: '+fit.small.join(' | '));
 // 2 overlap: church card against the other map furniture
 for(const id of [pick,reg]){
  await p.goto(BASE+'/tokyo/#church='+id,{waitUntil:'networkidle'});await p.reload({waitUntil:'networkidle'});await p.waitForTimeout(350);
  const ov=await p.evaluate(()=>{const d=document.querySelector('#details');if(!d||d.hidden||!d.getBoundingClientRect().height)return {open:false};
   const a=d.getBoundingClientRect(),hit=[];
   for(const s of ['#legend','#controls','#pinHint','#fold','#credits','#hover','#head',...(innerWidth>820?['#tabs']:[])]){const e=document.querySelector(s);if(!e||e.hidden)continue;const r=e.getBoundingClientRect();if(!r.width||!r.height||getComputedStyle(e).display==='none')continue;
    const x=Math.min(a.right,r.right)-Math.max(a.left,r.left),y=Math.min(a.bottom,r.bottom)-Math.max(a.top,r.top);if(x>2&&y>2)hit.push(s+' '+Math.round(x)+'x'+Math.round(y))}
   const close=d.querySelector('button');const cr=close&&close.getBoundingClientRect();
   return {open:true,hit,inside:a.left>=-1&&a.right<=innerWidth+1&&a.top>=-1&&(innerWidth>820?a.bottom<=innerHeight+1:a.bottom+scrollY<=document.documentElement.scrollHeight+1),scrolls:d.scrollHeight>d.clientHeight+2?getComputedStyle(d).overflowY:'fits',
    closeOk:!!cr&&cr.top>=0&&cr.bottom<=innerHeight&&cr.width>=32&&cr.height>=32,text:d.innerText.length}});
  ok(ov.open,tag+' church card opens for '+id);
  if(ov.open){ok(!ov.hit.length,tag+' card '+id+' overlaps '+ov.hit.join(', '));ok(ov.inside,tag+' card '+id+' extends outside the window');
   ok(ov.scrolls==='fits'||/auto|scroll/.test(ov.scrolls),tag+' card '+id+' content cut off ('+ov.scrolls+')');ok(ov.closeOk,tag+' card '+id+' close button not reachable')}}
 // 3 About this index, findings, Japanese
 await p.goto(BASE+'/tokyo/#v=about',{waitUntil:'networkidle'});await p.reload({waitUntil:'networkidle'});
 await p.locator('button[data-act="index"]:visible').first().click();await p.waitForTimeout(250);
 const dlg=await p.evaluate(()=>{const m=document.querySelector('#modal'),r=m.getBoundingClientRect();return {rows:m.querySelectorAll('.cov tr').length,inside:r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight}});
 ok(dlg.rows>10,tag+' About this index table rows '+dlg.rows);ok(dlg.inside,tag+' About this index dialog outside window');
 await p.keyboard.press('Escape');
 await p.goto(BASE+'/tokyo/#v=find',{waitUntil:'networkidle'});await p.reload({waitUntil:'networkidle'});
 const f=await p.evaluate(()=>({n:document.querySelectorAll('.cmp table').length,scroll:document.documentElement.scrollWidth-innerWidth,src:[...document.querySelectorAll('.story')].slice(-3).every(s=>s.querySelector('a.ext')&&/Limits/.test(s.innerText))}));
 ok(f.n===3,tag+' three comparisons on Findings ('+f.n+')');ok(f.scroll<=0,tag+' Findings sideways scroll');ok(f.src,tag+' each comparison has a source link and limits');
 await p.goto(BASE+'/tokyo/?lang=ja#v=find',{waitUntil:'networkidle'});
 ok(await p.evaluate(()=>document.querySelector('link[rel=canonical]').href.endsWith('?lang=ja')&&/東京/.test(document.title)),tag+' Japanese map canonical and title');
 ok(await p.evaluate(()=>document.documentElement.lang==='ja'&&document.querySelectorAll('.cmp table').length===3&&/限界/.test(document.body.innerText)),tag+' Japanese Findings');
 ok(!errs.length,tag+' script errors '+errs.join(' | '));
 await ctx.close()}
// 4 roads on demand
{const p=await b.newPage();const reqs=[];p.on('request',r=>reqs.push(r.url()));await p.route('**/*',r=>new URL(r.request().url()).host===host?r.continue():r.abort());
 await p.goto(BASE+'/tokyo/',{waitUntil:'networkidle'});await p.click('button[data-panel="x"]');await p.locator('#roads').check();await p.waitForLoadState('networkidle');await p.waitForTimeout(300);
 ok(reqs.some(u=>u.includes('context.json')),'roads switch downloads the base map');await p.close()}
// 5 text pages
{const p=await b.newPage({javaScriptEnabled:false});await p.route('**/*',r=>new URL(r.request().url()).host===host?r.continue():r.abort());
 await p.goto(BASE+'/tokyo/');const t=await p.evaluate(()=>document.body.innerText);ok(/436|listings/.test(t)&&t.length>600,'no-script summary present ('+t.length+' chars)');
 const sm=fs.readFileSync(path.join(ROOT,'sitemap.xml'),'utf8').match(/https:\/\/churchmaps\.org\/tokyo\/[^<]*/g);ok(sm.length===52,'sitemap Tokyo URLs '+sm.length);
 // hreflang pairs, one canonical, structured data that parses, analytics tag
 {const info={};for(const u of sm){const f=u.replace('https://churchmaps.org/','');const file=path.join(ROOT,f.endsWith('/')?f+'index.html':f);if(!file.endsWith('.html'))continue;const h=fs.readFileSync(file,'utf8');
   const canon=[...h.matchAll(/<link rel="canonical" href="([^"]+)"/g)].map(m=>m[1]),alt={};for(const m of h.matchAll(/<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"/g))alt[m[1]]=m[2];
   let ld=true;for(const m of h.matchAll(/<script type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g)){try{JSON.parse(m[1])}catch(e){ld=false}}
   info[u]={canon,alt,ld,lang:(h.match(/<html lang="([^"]+)"/)||[])[1],tag:h.includes('G-SY36GE11P8'),crumb:h.includes('BreadcrumbList'),title:(h.match(/<title>([^<]*)/)||[])[1]}}
  let bad=0;const titles=new Set;for(const [u,i] of Object.entries(info)){if(u.includes('/research/'))continue;const say=m=>{bad++;console.log('  '+u+': '+m)};
   if(i.canon.length!==1||i.canon[0]!==u)say('canonical '+i.canon.join(','));if(!i.ld)say('structured data does not parse');if(!i.tag)say('no analytics tag');
   if(titles.has(i.title))say('duplicate title');titles.add(i.title);
   if(u==='https://churchmaps.org/tokyo/'){if(!i.alt.en||!i.alt.ja||!i.alt['x-default'])say('map hreflang incomplete');continue}
   if(!i.crumb)say('no breadcrumb data');const ja=u.includes('/tokyo/ja/');if(i.lang!==(ja?'ja':'en'))say('html lang '+i.lang);
   if(i.alt[ja?'ja':'en']!==u)say('hreflang does not name itself');const twin=i.alt[ja?'en':'ja'];if(!info[twin])say('twin missing '+twin);else if(info[twin].alt[ja?'ja':'en']!==u)say('twin does not point back');
   if(i.alt['x-default']!==i.alt.en)say('x-default')}
  ok(!bad,'hreflang, canonical, structured data or analytics problems: '+bad)}
 let dead=0,links=0,faq=0;for(const u of sm){const r=await p.goto(u.replace('https://churchmaps.org',BASE));if(!r||r.status()!==200){dead++;console.log('dead',u);continue}
  if(u.endsWith('/facts/'))faq=await p.evaluate(()=>{const j=JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent);return j['@graph'].find(x=>x['@type']==='FAQPage').mainEntity.length});
  for(const h of await p.evaluate(()=>[...document.querySelectorAll('a[href]')].map(a=>a.href))){if(!h.startsWith(BASE)&&!h.startsWith('https://churchmaps.org/tokyo'))continue;links++;
   const f=h.replace(BASE,'').replace('https://churchmaps.org','').split('#')[0].split('?')[0];const file=path.join(ROOT,f.endsWith('/')?f+'index.html':f);if(!process.env.BASE&&!fs.existsSync(file)){dead++;console.log('dead link',h,'on',u)}}}
 for(const [f,need] of [['index.html',['/tokyo/facts/','/tokyo/ward/','/tokyo/ja/facts/','/tokyo/ja/ward/']],['research/index.html',['/tokyo/facts/','/tokyo/ward/']]]){const h=fs.readFileSync(path.join(ROOT,f),'utf8');for(const x of need)ok(h.includes('href="'+x+'"'),f+' links to '+x)}
 ok(!dead,'dead pages or links '+dead+' of '+links);ok(faq===20,'FAQ structured data questions '+faq);await p.close()}
await b.close();if(server)server.close();console.log(fail?fail+' FAILED':'PASS tokyo_check: '+SIZES.length+' window sizes');process.exit(fail?1:0)})()
