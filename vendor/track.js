/* Usage events for Google Analytics, shared by the New York, Tokyo and Shenzhen maps
   (the London and Hong Kong maps keep their own copy in their repositories).
   Sends only what was done (searched, opened a church, exported an image, copied a link),
   never who did it. Nothing here can break the page: if the Google tag is blocked,
   gtag only fills an unused array.
   A map tells this file that a church card was opened with:
     document.dispatchEvent(new CustomEvent('cm:church',{detail:{name:'…'}}))  */
(function(){try{
 const send=(n,p)=>{try{if(typeof gtag==='function')gtag('event',n,p||{})}catch(e){}};
 const city=(document.currentScript&&document.currentScript.dataset.map)||'';
 const SEARCH=new Set(['q','query','cq']);
 const EXPORT=new Set(['ux12exp','hkexp','expimg','bexp']);
 const SHARE=new Set(['uxcopy','sharev']);
 let t=0,last='';
 document.addEventListener('input',e=>{const q=e.target;if(!q||!SEARCH.has(q.id))return;clearTimeout(t);
  t=setTimeout(()=>{const v=(q.value||'').trim().slice(0,60);if(v.length<2||v===last)return;last=v;send('search',{search_term:v,map:city})},1500)},true);
 document.addEventListener('click',e=>{const b=e.target&&e.target.closest&&e.target.closest('button,a');if(!b)return;const act=b.dataset&&b.dataset.act;
  if(EXPORT.has(b.id)||act==='export')send('export_image',{map:city});
  else if(SHARE.has(b.id)||act==='share'||(b.classList&&b.classList.contains('uxshare')))send('share',{method:'copy_link',map:city});
  else if(b.tagName==='A'&&b.closest('[data-track-links]'))send('church_link',{link_text:(b.textContent||'').replace(/\s+/g,' ').trim().slice(0,40),map:city});
 },true);
 let lastCh='',lastAt=0;
 document.addEventListener('cm:church',e=>{const n=String((e.detail&&e.detail.name)||'').replace(/\s+/g,' ').trim().slice(0,80);const now=Date.now();
  if(!n||(n===lastCh&&now-lastAt<3000))return;lastCh=n;lastAt=now;send('select_content',{content_type:'church',item_id:n,map:city})});
}catch(e){}})();
