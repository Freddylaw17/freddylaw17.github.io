// Phone UX audit: per city x viewport, checks objective layout rules and saves screenshots.
const { chromium } = require('playwright');
const VPS = process.env.VPS?JSON.parse(process.env.VPS):[[360,740],[375,667],[390,844],[430,932]];
const cities = process.argv[2].split(',');
const tag = process.argv[3]||'before';
(async()=>{
 const b = await chromium.launch();
 const all={};
 for (const c of cities) for (const [w,h] of VPS){
  const ctx = await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:true,hasTouch:true});
  const p = await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
  await p.goto('http://localhost:8765/'+c+'/',{waitUntil:'load'}); await p.waitForTimeout(2500);
  const r = await p.evaluate(()=>{
   const W=innerWidth; const res={layoutW:W, docW:document.documentElement.scrollWidth, problems:[]};
   const box=e=>e&&e.getBoundingClientRect();
   const vis=e=>{if(!e)return false;const s=getComputedStyle(e);const r=e.getBoundingClientRect();return s.display!=='none'&&s.visibility!=='hidden'&&r.width>0&&r.height>0};
   const name=e=>(e.id?'#'+e.id:'')+(e.textContent||'').trim().slice(0,22);
   // header controls on one row and inside screen
   const hdr=[...document.querySelectorAll('.topbar button,.topbar a.pill,.topbar a[class*=lang],.uxhdr button,.uxhdr a')].filter(vis);
   const tops=new Set(hdr.map(e=>Math.round(box(e).top/10)));
   res.headerRows=tops.size;
   hdr.forEach(e=>{const r=box(e); if(r.right>W+1||r.left<-1)res.problems.push('header clipped: '+name(e)); if(r.height>48)res.problems.push('header button wraps: '+name(e))});
   // main tabs (Map/Findings...) wraps
   document.querySelectorAll('.views button').forEach(e=>{if(vis(e)&&e.scrollWidth>e.clientWidth+1)res.problems.push('tab text cut: '+name(e))});
   // map buttons
   const map=document.querySelector('.main'); const mr=box(map);
   const mb=[...document.querySelectorAll('.mapbtns .pill, .mapbtns button')].filter(vis);
   const zoom=document.querySelector('.leaflet-control-zoom'); const zr=zoom&&vis(zoom)?box(zoom):null;
   const ov=(a,b)=>a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1;
   mb.forEach((e,i)=>{const r=box(e); if(r.right>mr.right+1||r.left<mr.left-1)res.problems.push('map button off map: '+name(e));
     if(zr&&ov(r,zr))res.problems.push('map button under zoom: '+name(e));
     if(e.scrollWidth>e.clientWidth+1||r.height>44)res.problems.push('map button text wraps/cut: '+name(e));
     mb.slice(i+1).forEach(f=>{if(ov(r,box(f)))res.problems.push('map buttons overlap: '+name(e)+' / '+name(f))});});
   res.mapTopOnScreen=Math.round(mr.top); res.mapVisiblePx=Math.round(Math.max(0,Math.min(innerHeight,mr.bottom)-Math.max(0,mr.top)));
   if(res.mapVisiblePx<innerHeight*0.4)res.problems.push('map only '+res.mapVisiblePx+'px of first screen');
   // labels on map wider than map
   document.querySelectorAll('.leaflet-tooltip, .sitelab').forEach(e=>{if(vis(e)){const r=box(e); if(r.width>mr.width*0.8)res.problems.push('map label too wide: '+name(e))}});
   // side tabs
   document.querySelectorAll('.side .tabs button, .stabs button, [role=tablist] button').forEach(e=>{if(vis(e)&&box(e).height>48)res.problems.push('side tab wraps: '+name(e))});
   // any element overflowing the viewport horizontally (non-map)
   let n=0; for(const e of document.querySelectorAll('body *')){ if(e.closest('.leaflet-pane,.leaflet-map-pane,svg'))continue; if(!vis(e))continue; const r=box(e); if(r.right>W+2&&getComputedStyle(e).position!=='fixed'){ if(n++<4)res.problems.push('overflows screen: '+(e.className||e.tagName).toString().slice(0,30)+' '+name(e)+' →'+Math.round(r.right));}}
   if(document.documentElement.scrollWidth>W+1)res.problems.push('page scrolls sideways ('+document.documentElement.scrollWidth+')');
   return res;});
  // legend open state
  const lg = await p.$('#blegend'); 
  if (lg){ const t=await lg.textContent(); if(/Show/.test(t)) {await lg.click(); await p.waitForTimeout(300);} 
    const l2 = await p.evaluate(()=>{const L=document.querySelector('.wlegend'); const M=document.querySelector('.main').getBoundingClientRect(); if(!L||getComputedStyle(L).display==='none')return null; const r=L.getBoundingClientRect(); const out=[]; 
      if(r.top<M.top-1)out.push('legend runs above map top'); if(r.right>M.right+1)out.push('legend off right edge');
      const bs=[...document.querySelectorAll('.mapbtns .pill')]; bs.forEach(b=>{const q=b.getBoundingClientRect(); if(r.left<q.right&&q.left<r.right&&r.top<q.bottom&&q.top<r.bottom)out.push('legend covers button '+b.textContent.trim().slice(0,15))});
      if(r.height>M.height*0.75)out.push('legend covers '+Math.round(100*r.height/M.height)+'% of map height');
      return out;});
    if(l2) r.problems.push(...l2.map(x=>'[legend open] '+x));
    await p.screenshot({path:`/tmp/ux/${tag}_${c}_${w}_legend.png`});
  }
  await p.screenshot({path:`/tmp/ux/${tag}_${c}_${w}.png`});
  // tap middle of map -> card
  const mr = await p.evaluate(()=>{const r=document.querySelector('.main').getBoundingClientRect(); return {x:r.left+r.width*0.55,y:r.top+r.height*0.45}});
  if (lg){ const t=await lg.textContent(); if(/Hide/.test(t)) {await lg.click(); await p.waitForTimeout(200);} }
  await p.mouse.click(mr.x, mr.y); await p.waitForTimeout(600);
  const cr = await p.evaluate(()=>{const C=[...document.querySelectorAll('.card')].find(e=>getComputedStyle(e).display!=='none'&&e.getBoundingClientRect().height>0); if(!C)return ['no card after tap']; const r=C.getBoundingClientRect(); const M=document.querySelector('.main').getBoundingClientRect(); const out=[]; if(r.right>innerWidth+1)out.push('card off screen'); if(r.height>M.height*0.85)out.push('card covers '+Math.round(100*r.height/M.height)+'% of map');
    const x=C.querySelector('button.x,.close,[aria-label*=lose]'); if(!x)out.push('card no close button'); else {const q=x.getBoundingClientRect(); if(q.width<24||q.height<24)out.push('card close button '+Math.round(q.width)+'x'+Math.round(q.height));}
    if(C.scrollWidth>C.clientWidth+1)out.push('card scrolls sideways'); return out;});
  r.problems.push(...cr.map(x=>'[card] '+x));
  await p.screenshot({path:`/tmp/ux/${tag}_${c}_${w}_card.png`});
  // other views
  for (const v of ['Findings','Compare','Method']){
    const btn = await p.$(`.views button:has-text("${v}")`); if(!btn) continue; await btn.click(); await p.waitForTimeout(500);
    const o = await p.evaluate(()=>{const W=innerWidth; const out=[]; let n=0; for(const e of document.querySelectorAll('body *')){ if(e.closest('.leaflet-container,svg'))continue; const s=getComputedStyle(e); const r=e.getBoundingClientRect(); if(s.display==='none'||r.width===0||r.bottom<0)continue; if(r.right>W+2&&s.position!=='fixed'&&!e.closest('[style*=overflow],.tablewrap,.tw')){if(n++<3)out.push((e.className||e.tagName).toString().slice(0,25)+' →'+Math.round(r.right));}} if(document.documentElement.scrollWidth>W+1)out.push('page scrolls sideways'); return out;});
    r.problems.push(...o.map(x=>`[${v}] overflow: `+x));
    await p.screenshot({path:`/tmp/ux/${tag}_${c}_${w}_${v}.png`,fullPage:false});
  }
  r.errors=errs.slice(0,2);
  all[c+'@'+w]=r; await ctx.close();
 }
 require('fs').writeFileSync(`/tmp/ux/${tag}.json`,JSON.stringify(all,null,1));
 for (const k in all){ const r=all[k]; console.log(k,'layoutW',r.layoutW,'hdrRows',r.headerRows,'map',r.mapVisiblePx,'px', r.errors.length?'ERR '+r.errors:''); [...new Set(r.problems)].forEach(x=>console.log('   -',x)); }
 await b.close();
})();
