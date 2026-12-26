/* Usage events for Google Analytics. Shared by the London and Hong Kong maps.
   Sends only what was done (searched, opened a church, exported, copied a link), never who did it.
   Nothing here can break the page: if the Google tag is blocked, gtag only fills an unused array. */
(function(){try{
 const send=(n,p)=>{try{if(typeof gtag==='function')gtag('event',n,p||{})}catch(e){}};
 const city=(document.currentScript&&document.currentScript.dataset.map)||'London';
 let t=0,last='';
 document.addEventListener('input',e=>{const q=e.target;if(!q||q.id!=='q')return;clearTimeout(t);
  t=setTimeout(()=>{const v=(q.value||'').trim().slice(0,60);if(v.length<2||v===last)return;last=v;send('search',{search_term:v,map:city})},1500)},true);
 document.addEventListener('click',e=>{const b=e.target&&e.target.closest&&e.target.closest('button,a');if(!b)return;
  if(b.id==='ux12exp'||b.id==='hkexp')send('export_image',{map:city});
  else if(b.id==='uxcopy'||b.id==='sharev'||(b.classList&&b.classList.contains('uxshare')))send('share',{method:'copy_link',map:city});
  else if(b.tagName==='A'&&b.closest('#uxgo,#go'))send('church_link',{link_text:(b.textContent||'').replace(/\s+/g,' ').trim().slice(0,40),map:city});
 },true);
 const seen=new WeakSet();
 const look=()=>{const g=document.getElementById('uxgo')||document.getElementById('go');if(!g||seen.has(g))return;seen.add(g);
  const c=g.parentElement,h=c&&c.querySelector('h2,h3');send('select_content',{content_type:'church',item_id:((h&&h.textContent)||'').replace(/\s+/g,' ').trim().slice(0,80),map:city})};
 let k=0;new MutationObserver(()=>{if(k)return;k=setTimeout(()=>{k=0;look()},300)}).observe(document.documentElement,{childList:true,subtree:true});
}catch(e){}})();
