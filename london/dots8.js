/* ===== Round 8 (5 Dec 2026): one-tap "Hide churches / Show churches" on the map =====
   The label always says what the map shows now (church layer on or off), whatever turned it on:
   zooming in, "Show them now", a filter, or Areas > "Church points".
   Hide = Areas > Church points "None" (S.pts, select #wpts), so both controls agree.
   Show = restore the last points choice, then press the existing "Show them now" if the map still waits for zoom.
   Choosing a church from the list or search brings the points back. */
(function(){try{
 if(typeof S==='undefined'||typeof update!=='function'||typeof map==='undefined'||typeof mk==='undefined')return;
 const st=document.createElement('style');
 st.textContent='.ldx .uxleg>.uxlegt.ux8row{display:flex!important;flex-wrap:nowrap;gap:6px;border:0;background:none;box-shadow:none;padding:0;min-height:0}'+
 '.ldx .ux8row>button{font:600 var(--fs-2) var(--f-body);min-height:32px;padding:4px 12px;border:1px solid var(--line);border-radius:16px;background:var(--panel);color:var(--ink);box-shadow:var(--shadow);cursor:pointer;display:inline-flex;align-items:center;gap:6px;white-space:nowrap}'+
 '.ldx .ux8row>button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}'+
 '.ldx .ux8row svg{width:16px;height:16px;flex:none}';
 document.head.appendChild(st);
 let last=(S.pts&&S.pts!=='none')?S.pts:'all';
 const eyeOn='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/></svg>';
 const eyeOff='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 3l18 18"/><path d="M10.6 5.1A10.9 10.9 0 0 1 12 5c7 0 11 7 11 7a18 18 0 0 1-3.2 4.1M6.6 6.6C3.2 8.5 1 12 1 12s4 7 11 7c1.8 0 3.4-.4 4.8-1.1"/></svg>';
 const b=document.createElement('button');b.type='button';b.className='ux8dots';
 const shown=()=>map.hasLayer(mk);
 function paint(){const on=shown();b.setAttribute('aria-pressed',String(on));
  b.innerHTML=on?eyeOn+'Hide churches':eyeOff+'Show churches';
  b.title=on?'Hide the church points to see the area colours clearly':'Show the church points'}
 function setPts(v){S.pts=v;const sel=document.getElementById('wpts');if(sel)sel.value=v;update()}
 function show(){if(S.pts==='none')setPts(last);if(!shown()){const z=document.getElementById('uxzhb');if(z)z.click()}if(!shown())mk.addTo(map);paint()}
 function hide(){if(S.pts!=='none')last=S.pts||'all';setPts('none');if(shown())mk.remove();paint()}
 b.onclick=()=>shown()?hide():show();
 map.on('layeradd layerremove',e=>{if(e.layer===mk)paint()});
 const sel=document.getElementById('wpts');
 if(sel)sel.addEventListener('change',()=>{if(sel.value!=='none')last=sel.value;setTimeout(paint,0)});
 /* choosing a church should never leave it invisible */
 if(typeof select==='function'){const _s=select;select=function(n){const r=_s.apply(this,arguments);if(n&&S.pts==='none')show();return r}}
 function mount(){const L=document.getElementById('uxleg');if(!L)return false;const t=L.querySelector(':scope>.uxlegt');if(!t)return false;
  const row=document.createElement('div');row.className='uxlegt ux8row';t.replaceWith(row);row.appendChild(t);row.appendChild(b);paint();return true}
 if(!mount()){let n=0;const iv=setInterval(()=>{if(mount()||++n>40)clearInterval(iv)},250)}
}catch(e){console.warn('round 8 dots toggle',e)}})();
