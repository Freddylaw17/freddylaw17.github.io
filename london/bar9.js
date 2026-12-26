/* ===== Round 10 (5 Dec 2026): phone control bar under the map =====
   Freddy: on a phone a finger on the map moves the map, so the buttons along the map's bottom edge
   (Show legend, Show churches, zoom) were hard to press. On screens up to 820 px wide:
   - "Show legend" and "Show/Hide churches" move out of the map into a solid bar under it (44 px tall buttons).
   - zoom +/- moves to the top right (below "Show them now"), away from the bottom edge and the tab bar.
   - the map is sized so map, bar and the Churches / Areas / Layers tabs all fit in the first screen.
   A 20 px strip is left clear at the bottom of the first screen (9 Dec 2026): the browser toolbar and
   the swipe-home gesture sit there, so the tab row must not touch the screen edge.
   Desktop is unchanged. The legend panel itself still opens over the map. */
(function(){try{
 if(typeof map==='undefined')return;
 const PH=()=>matchMedia('(max-width:820px)').matches;
 const mainEl=document.querySelector('.main');if(!mainEl)return;
 const st=document.createElement('style');
 st.textContent='.b10bar[hidden]{display:none!important}'+
 '@media (max-width:820px){'+
 '.ldx .b10bar{order:2;background:var(--panel);border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:8px max(12px,env(safe-area-inset-left,0px));display:flex;gap:8px;align-items:center;position:relative;z-index:5}'+
 '.ldx .b10bar .ux8row{display:flex!important;gap:8px;flex-wrap:nowrap;width:100%;border:0!important;background:none!important;box-shadow:none!important;padding:0!important;min-height:0!important;border-radius:0!important;margin:0!important}'+
 '.ldx .b10bar .ux8row>button{min-height:44px!important;box-shadow:none!important;padding:0 14px!important;font-size:15px!important;flex:0 1 auto}'+
 '.ldx .main.b10on{height:var(--b10H,60vh)!important}'+
 '.ldx .main.b10on .leaflet-top.leaflet-right .leaflet-control-zoom{margin-top:70px;margin-right:8px}'+
 '.ldx .main.b10on .leaflet-control-zoom a{width:40px!important;height:40px!important;line-height:40px!important;font-size:20px!important}'+
 '}';
 document.head.appendChild(st);
 let bar=document.getElementById('b10bar');/* written in index.html since 9 Dec 2026 */
 if(!bar){bar=document.createElement('div');bar.className='b10bar';bar.id='b10bar';bar.setAttribute('role','toolbar');bar.setAttribute('aria-label','Map controls');
 mainEl.insertAdjacentElement('afterend',bar)}
 let row=null,rowHome=null;
 function grabRow(){if(row)return true;const L=document.getElementById('uxleg');if(!L)return false;const r=L.querySelector(':scope>.ux8row')||L.querySelector(':scope>.uxlegt');if(!r)return false;row=r;rowHome=L;return true}
 function fit(){if(!PH()||bar.hidden){map.invalidateSize();return}
  const top=mainEl.getBoundingClientRect().top+scrollY,bh=bar.offsetHeight,tb=document.querySelector('.uxtabs'),th=tb&&tb.offsetParent?tb.offsetHeight:0;
  document.documentElement.style.setProperty('--b10H',Math.max(260,Math.round(Math.min(innerHeight,(window.visualViewport||{}).height||innerHeight)-top-bh-th-150))+'px');map.invalidateSize()}
 function place(){const p=PH();grabRow();bar.hidden=!p;mainEl.classList.toggle('b10on',p);
  if(row){if(p&&row.parentNode!==bar)bar.appendChild(row);if(!p&&row.parentNode!==rowHome)rowHome.insertBefore(row,rowHome.firstChild)}
  const mc=map.getContainer(),z=mc.querySelector('.leaflet-control-zoom'),tr=mc.querySelector('.leaflet-top.leaflet-right'),br=mc.querySelector('.leaflet-bottom.leaflet-right');
  if(z&&tr&&br){const want=p?tr:br;if(z.parentNode!==want)want.appendChild(z)}
  setTimeout(fit,60);setTimeout(fit,400)}
 place();addEventListener('resize',place);
 if(window.ResizeObserver)new ResizeObserver(()=>{if(PH())fit()}).observe(bar);
 if(!row){let n=0;const iv=setInterval(()=>{if(grabRow()){clearInterval(iv);place()}else if(++n>40)clearInterval(iv)},250)}
}catch(e){console.warn('round 10 phone bar',e)}})();
