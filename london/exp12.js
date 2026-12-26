/* ===== Round 12 (11 Dec 2026): "Export image" — the current map as one picture that reads on its own =====
   The picture carries: the area, which churches are shown, what the colours mean, the legend,
   the data date and source, and the link back to this exact view. Drawn by mapexport.js.
   It is always drawn in the light theme, because slides and print are usually white. */
(function(){try{
 if(typeof S==='undefined'||typeof map==='undefined'||typeof WM==='undefined'||!window.exportMapImage)return;
 const N=x=>Number(x).toLocaleString('en-GB');
 const today=()=>new Date().toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'});
 const dataDate=()=>{try{return (META.about.match(/Updated (\d{1,2} \w+ \d{4})/)||[])[1]||''}catch(e){return ''}};
 function viewUrl(){try{window.UX&&UX.save(true)}catch(e){}
  return (/^https?:$/.test(location.protocol)?location.origin+location.pathname:'https://churchmaps.org/london/')+(location.hash||'')}
 function config(){
  const m=S.wm!=='off'&&WM[S.wm]||null,w=S.wsel&&typeof WBY!=='undefined'&&WBY[S.wsel],n=(S.rows||[]).length,tot=DATA.length;
  const d=S.sel!=null&&DATA.find(x=>x.n===S.sel);
  const chips=[...document.querySelectorAll('#chips .chip')].map(c=>c.textContent.replace(/\s*×\s*$/,'').trim()).filter(Boolean);
  const dots=typeof mk!=='undefined'&&map.hasLayer(mk);
  const area=w?`${w.n}, ${w.b}`:d?`${d.name}${d.borough?', '+d.borough:''}`:(S.f&&S.f.bor)||'London';
  const shown=!dots?'Church points not shown':n<tot?`Showing ${N(n)} church${n===1?'':'es'}${chips.length?': '+chips.join('; '):''}`:`Showing all ${N(tot)} churches`;
  const churchy=m&&/^(Index|Churches)$/.test(m.g||'');
  const colour=!m?'No area colours':`Colour: ${m.label}${n<tot&&churchy?` (all ${N(tot)} churches)`:''}`;
  const el=document.getElementById('wlegend'),wis=el&&el.querySelector('.wis');let sw=[],lo='',hi='';
  if(m&&wis){sw=[...wis.querySelectorAll('button')].map(b=>getComputedStyle(b.querySelector('i')||b).backgroundColor);if(wis.classList.contains('rev'))sw.reverse();
   const e=el.querySelectorAll('.uxends span');if(e.length===2){lo=e[0].textContent.trim();hi=e[1].textContent.trim()}}
  const mean=((document.getElementById('uxmean')||{}).textContent||'').trim();
  const scope=typeof scopeText==='function'?scopeText():'';
  return {title:[area,shown,colour],
   legend:m?{title:m.label,mean,swatches:sw,lo,hi,notes:[scope,dots?'Churches with no confirmed meeting place are drawn at the centre of their ward.':'']}:null,
   footer:[`Data updated ${dataDate()}${m&&m.src?' · '+m.src:''}`,`5000 London Churches and London Data, Freddy Law · open data (ODbL) · exported ${today()}`],
   url:viewUrl(),sel:d&&d.lat?{lat:d.lat,lng:d.lon}:null,bg:getComputedStyle(document.documentElement).getPropertyValue('--land').trim()||'#eef0f3'}}
 const wait=ms=>new Promise(r=>setTimeout(r,ms));
 async function run(){
  const root=document.documentElement,had=root.dataset.theme,isDark=had==='dark'||(had!=='light'&&matchMedia('(prefers-color-scheme: dark)').matches);
  if(isDark){root.dataset.theme='light';try{update()}catch(e){}await wait(120)}
  try{return await exportMapImage(map,L,config())}
  finally{if(isDark){if(had)root.dataset.theme=had;else delete root.dataset.theme;try{update()}catch(e){}}}}
 window.LDexport=run;
 const b=document.createElement('button');b.type='button';b.className='ux12exp';b.id='ux12exp';b.title='Save the current map as a picture, with its legend, date and link, for a slide or a message';
 b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3v12"/><path d="M7 10l5 5 5-5"/><path d="M4 20h16"/></svg><span class="ux12t">Export image</span>';b.setAttribute('aria-label','Export image');
 {const st=document.createElement('style');st.textContent='@media (max-width:820px){.ux12exp .ux12t{display:none}.ldx .ux8row>button.ux12exp{padding:4px 10px;min-width:44px;justify-content:center}}';document.head.appendChild(st)}
 b.onclick=async()=>{b.disabled=true;try{const r=await run();saveMapImage(r,'churchmaps-london-'+new Date().toISOString().slice(0,10)+'.png');if(typeof xtoast==='function')xtoast('Map image saved. It carries the legend, the date and a link back to this view.')}
  catch(e){if(typeof xtoast==='function')xtoast('The image could not be made'+(/secur|taint/i.test(String(e))?': turn off the satellite layer and try again.':'.'))}
  finally{b.disabled=false}};
 function place(){const row=document.querySelector('.ux8row');if(!row||row.contains(b))return !!row;row.appendChild(b);return true}
 if(!place()){let k=0;const t=setInterval(()=>{if(place()||++k>40)clearInterval(t)},150)}
}catch(e){}})();
