/* London Data round 8 (8 Dec 2026): actuarial review steps 2-4.
   (Steps 2 and 3, on attendance estimates, were removed on 10 Dec 2026 with the estimates.)
   4. Ward card: "By 2041" adds a slower-delivery case (half of projected growth arrives).
   Loaded after ur7.js / bar9.js. */
(function(){try{
const N=x=>Number(x).toLocaleString('en-GB');
const st=document.createElement('style');st.textContent='.atg.lowc{background:#fff4d6;color:#7a4b00;border:1px solid #e0b860}.act8n{margin-top:4px;font-size:12px;color:var(--muted,#555)}.uxact8{margin-top:4px}';document.head.appendChild(st);

/* ---- step 4: slower growth case on ward cards ---- */
const U=window.UR7,R=U&&U.m&&U.m.R;
if(typeof WD!=='undefined'&&R){
 WD.forEach(w=>{if(w.p41g==null||w.new41==null)return;const p21=w.p41g-w.new41;w.gr41x=p21>0?w.new41/p21:0;
  w.needSlow=Math.max(0,Math.ceil((w.p41g-w.new41/2)/R)-(w.chc||0))});
 const tot=WD.reduce((t,w)=>t+(w.needSlow||0),0);
 if(typeof WM!=='undefined'&&WM.need41&&!/half of the projected/.test(WM.need41.src))WM.need41.src+=' If only half of the projected growth arrives by 2041 (as happened within 8 to 9 years in past fast-growing areas of London), the London total would be about '+N(tot)+'.';
 const deco=c=>{const w=WD.find(x=>x.c===c),ci=document.querySelector('#card .card-in');if(!w||!ci||ci.querySelector('.uxact8'))return;
  if(!(w.new41>=500&&w.gr41x>=.2))return;
  const b=[...ci.querySelectorAll('.uxg41')].find(e=>/By 2041/.test(e.textContent));if(!b)return;
  const r10=v=>N(Math.round(v/10)*10);
  b.insertAdjacentHTML('beforeend',`<p class="uxact8"><b>If building is slower:</b> in past fast-growing areas of London only about half of the projected growth arrived within 8 to 9 years. With half (+${r10(w.new41/2)} residents), about <b>${N(w.needSlow)}</b> more church${w.needSlow===1?'':'es'} would match the London average${w.needSlow!==w.need41?` instead of ${N(w.need41||0)}`:''}.</p>`);
  if(typeof fitCard==='function')try{fitCard()}catch(e){}};
 if(typeof wardCard==='function'){const _wc=wardCard;wardCard=function(c){const r=_wc.apply(this,arguments);try{deco(c)}catch(e){console.warn('act8 card',e)}return r}}
}
}catch(e){console.warn('act8',e)}})();
