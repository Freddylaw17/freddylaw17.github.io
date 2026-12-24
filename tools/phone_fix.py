"""Phone layout fix for churchmaps.org city pages (23 Dec 2026).

Injects one <style id="phonefix"> and one <script id="phonefix-js"> block into each
page given on the command line. Idempotent: an older copy of the block is removed first,
so it can be re-run after a page is rebuilt (run it after the city's page.py / seo step).

Fixes (phones only, max-width 860px; desktop is pixel-identical):
 1. Header: language link and "Copy link" become compact icon buttons, so the
    Map/Findings/Compare/Method tabs stay on one row and nothing runs off the screen
    (Istanbul was 450 px wide on a 390 px phone; Madrid used two header rows).
 2. Map buttons never slide under the +/- zoom control; long labels stay on one line.
 3. The open legend sits above the map buttons instead of covering them, and scrolls
    if it is taller than the space left.
 4. The church/area card sits above the zoom control.
 5. The yellow notice shows 3 lines with a More/Less button, so the map gets more room.
 6. The "Zoom in to see church points" pill wraps instead of running off the screen (Spanish, Turkish).
 7. The "Version 1.0" badge never breaks over two lines (Dublin).
 8. Side-panel tabs ("Churches abroad") stay on one line.
 9. A page with two or more language versions (Brussels) gets one globe button with a language menu.
10. View tabs shrink their text (down to 11 px, language button to its code) until they fit, then wrap, whatever font the phone has.
11. The notice's More/Less button is in the page language (any language missing from the list L falls back to English and fails tests/phone_check.js).
12. Choosing a church or area in the list scrolls the map back into view, so the card that
    opens on the map is seen (before, on phones the card opened 500+ px above the screen and
    nothing seemed to happen; found in the UI/UX review of 24 Dec 2026).
13. Every map shows a "Church Maps" link to the home page at the start of the byline (all
    screen sizes; before, the only home link was in the no-JavaScript text).
14. While the full legend is closed on a phone, a small legend (measure name, colour bar,
    Lowest/Highest) stays on the map, so the area colours are never unexplained. Tapping it
    opens the full legend. It copies the page's own legend, so it is always in the page language.
15. Reading text is at least 12 px on a phone (list source line, card tag, nearby churches,
    small print, version badge); map credits 11 px (they were 9 px).
Usage: python3 phone_fix.py path/to/index.html [...]
"""
import re, sys

CSS = r"""<style id="phonefix">
.pf-lang,.pf-langmenu{display:none}
@media (max-width:860px){
 .views .lg{display:none}
 .uxhdr{position:relative}
 .uxhdr.pf-multi a.uxcopy{display:none!important}
 .uxhdr.pf-multi .pf-lang{display:inline-flex}
 .uxhdr .pf-lang::before{content:attr(data-short);font-size:16px}
 .pf-langmenu:not([hidden]){display:flex;flex-direction:column;position:absolute;right:0;top:calc(100% + 6px);z-index:2000;background:var(--panel,#fff);border:1px solid var(--line,#ccc);border-radius:12px;box-shadow:0 6px 24px rgba(0,0,0,.18);padding:6px;min-width:170px}
 .pf-langmenu button{border:0;background:none;text-align:left;padding:10px 12px;min-height:40px;font:inherit;font-weight:600;color:var(--accent,#2a2a8a);border-radius:8px;cursor:pointer}
 .pf-langmenu button:hover,.pf-langmenu button:focus{background:var(--bg,#f2f2f6)}
 .uxhdr{display:flex;flex-wrap:nowrap!important;gap:6px;align-items:stretch}
 .uxhdr .views{flex:1 1 auto;min-width:0}
 .uxhdr .views button{flex:1 1 auto;padding:8px 3px;font-size:13px;min-width:0}
 .uxhdr.pf-tight a.uxcopy::before{content:attr(data-code)}
 .uxhdr .views.pf-wrap button{white-space:normal;line-height:1.1;hyphens:auto;-webkit-hyphens:auto;padding:4px 2px}
 .uxhdr .uxcopy{flex:0 0 auto;min-width:40px;min-height:40px;padding:0 8px;font-size:0!important;display:inline-flex;align-items:center;justify-content:center;text-decoration:none}
 .uxhdr a.uxcopy{padding:0 6px;margin:0}
 .uxhdr a.uxcopy::after{content:none!important}
 .uxhdr a.uxcopy::before{content:attr(data-short);font-size:13px}
 .uxhdr .views{gap:0;padding:3px}
 .uxhdr #uxcopy::before{content:"\1F517";font-size:16px}
 .uxhdr #uxcopy.pf-done::before{content:"\2713";font-size:16px}
 .uxhdr #uxcopy.pf-bad::before{content:"\2715";font-size:16px}
 .mapbtns{right:52px;flex-wrap:wrap;gap:6px}
 .mapbtns .pill{white-space:nowrap;padding:7px 11px;font-size:13px}
 .wlegend{overflow:auto}
 .card{z-index:1001}
 .title .pv{white-space:nowrap}
 .zoomhint{max-width:calc(100% - 16px);white-space:normal;line-height:1.25;width:max-content}
 .zoomhint button{white-space:nowrap;flex:0 0 auto}
 .uxtab{white-space:nowrap;font-size:13px;padding-left:4px;padding-right:4px}
 .notice.pf-clamp .pf-ntxt{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
 .notice .pf-more{border:0;background:none;color:#402a00;font:inherit;font-weight:700;text-decoration:underline;padding:6px 0 0;min-height:32px;cursor:pointer}
 .pf-mini{position:absolute;left:8px;z-index:999;max-width:min(230px,calc(100% - 70px));background:var(--panel,#fff);border:1px solid var(--line,#d0d0d8);border-radius:10px;box-shadow:0 2px 10px rgba(0,0,0,.15);padding:5px 8px 4px;font:inherit;font-size:12px;line-height:1.25;text-align:left;color:inherit;cursor:pointer}
 .pf-mini[hidden]{display:none}
 .pf-mini .pf-mt{display:block;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .pf-mini .pf-mr{display:flex;height:8px;border-radius:3px;overflow:hidden;margin:3px 0 2px}
 .pf-mini .pf-mr i{flex:1}
 .pf-mini .pf-me{display:flex;justify-content:space-between;gap:8px;font-size:12px}
 /* 15. no reading text under 12 px on a phone (list source line, card tag, nearby churches, small print, version badge, map credits) */
 #list .rowb .r,#card .tag,#card button small,#card dd small,.title .pv{font-size:12px!important}
 .leaflet-control-attribution{font-size:11px!important;line-height:1.35}
}
@media (max-width:370px){ .uxhdr .views button{font-size:12px} }
</style>"""

JS = r"""<script id="phonefix-js">
(function(){
 var mq=matchMedia('(max-width:860px)');
 var L={en:['More','Less'],es:['Más','Menos'],tr:['Devamı','Daha az'],pt:['Mais','Menos'],fr:['Plus','Moins'],de:['Mehr','Weniger'],nl:['Meer','Minder'],it:['Altro','Meno'],ru:['Ещё','Свернуть'],id:['Lainnya','Tutup'],th:['เพิ่มเติม','ย่อ'],zh:['更多','收起'],ko:['더 보기','접기'],ja:['もっと見る','閉じる'],pl:['Więcej','Mniej'],am:['ተጨማሪ','ዝጋ'],ar:['المزيد','أقل'],sw:['Zaidi','Funga'],ms:['Lagi','Tutup'],hi:['और','कम'],vi:['Thêm','Thu gọn'],uk:['Більше','Менше'],el:['Περισσότερα','Λιγότερα'],he:['עוד','פחות'],fa:['بیشتر','کمتر'],sv:['Mer','Mindre'],da:['Mere','Mindre'],no:['Mer','Mindre'],nb:['Mer','Mindre'],fi:['Lisää','Vähemmän'],cs:['Více','Méně'],hu:['Több','Kevesebb'],ro:['Mai mult','Mai puțin'],yo:['Síwájú sí','Dín kù'],ha:['Ƙari','Rage'],zu:['Okwengeziwe','Okuncane'],af:['Meer','Minder'],tl:['Higit pa','Mas kaunti'],bn:['আরও','কম'],ur:['مزید','کم']};
 var lang=(document.documentElement.lang||'en').slice(0,2).toLowerCase(), T=L[lang]||L.en;
 // 1. compact header buttons
 document.querySelectorAll('.uxhdr a.uxcopy').forEach(function(a){
   var h=(a.getAttribute('hreflang')||a.getAttribute('lang')||'').slice(0,2).toUpperCase();
   a.setAttribute('data-short','\uD83C\uDF10 '+(h||a.textContent.trim().slice(0,2)));
   a.setAttribute('data-code',h||a.textContent.trim().slice(0,2));
   if(!a.getAttribute('aria-label'))a.setAttribute('aria-label',a.textContent.trim());
 });
 // several language versions: one globe button with a menu on phones
 var langs=[].slice.call(document.querySelectorAll('.uxhdr a.uxcopy')), hdr=document.querySelector('.uxhdr');
 var NM={en:'English',fr:'Français',nl:'Nederlands',de:'Deutsch',es:'Español',pt:'Português',it:'Italiano',tr:'Türkçe',ru:'Русский',id:'Bahasa Indonesia',th:'ไทย',zh:'中文',ko:'한국어',ja:'日本語',pl:'Polski'};
 if(hdr&&langs.length>1&&!hdr.querySelector('.pf-lang')){
   hdr.classList.add('pf-multi');
   var g=document.createElement('button'); g.type='button'; g.className='uxcopy pf-lang'; g.setAttribute('data-short','\uD83C\uDF10');
   g.setAttribute('aria-haspopup','true'); g.setAttribute('aria-expanded','false'); g.setAttribute('aria-label',langs.map(function(a){return a.title||a.textContent.trim()}).join(' / '));
   var menu=document.createElement('div'); menu.className='pf-langmenu'; menu.hidden=true;
   langs.forEach(function(a){var it=document.createElement('button'); it.type='button'; var h=(a.getAttribute('hreflang')||'').slice(0,2); it.textContent=NM[h]||a.textContent.trim(); it.lang=h; it.onclick=function(){a.click()}; menu.appendChild(it)});
   var cpy=document.getElementById('uxcopy'); hdr.insertBefore(g,cpy||null); hdr.appendChild(menu);
   g.onclick=function(e){e.stopPropagation(); menu.hidden=!menu.hidden; g.setAttribute('aria-expanded',!menu.hidden)};
   document.addEventListener('click',function(e){if(!menu.hidden&&!menu.contains(e.target)){menu.hidden=true;g.setAttribute('aria-expanded','false')}});
   document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!menu.hidden){menu.hidden=true;g.setAttribute('aria-expanded','false');g.focus()}});
 }
 var cp=document.getElementById('uxcopy');
 if(cp){ var o=cp.textContent.trim(); cp.title=cp.title||o;
   new MutationObserver(function(){var t=cp.textContent.trim(), bad=/fail|error|no se pudo|non riuscit|falha|não foi|gagal|fehlgeschlagen|mislukt|kopyalanamad|nie uda|échec|не удалось|ไม่สำเร็จ|失敗|실패/i.test(t);
     cp.classList.toggle('pf-done',t!==o&&!bad); cp.classList.toggle('pf-bad',bad);}).observe(cp,{childList:true,characterData:true,subtree:true}); }
 // view tabs: shrink the text until every tab fits (fonts differ between phones), then allow two lines
 var vw=document.querySelector('.uxhdr .views');
 function fitTabs(){
   if(!vw)return; var bs=[].slice.call(vw.querySelectorAll('button'));
   var hd=vw.parentNode; vw.classList.remove('pf-wrap'); hd.classList.remove('pf-tight'); bs.forEach(function(b){b.style.fontSize=''});
   if(!mq.matches)return;
   var cut=function(){return bs.some(function(b){return b.offsetWidth&&b.scrollWidth>b.clientWidth+1})};
   for(var f=12.5;f>=11.5&&cut();f-=0.5)bs.forEach(function(b){b.style.fontSize=f+'px'});
   if(cut())hd.classList.add('pf-tight');
   if(cut())bs.forEach(function(b){b.style.fontSize='11px'});
   if(cut())vw.classList.add('pf-wrap');
 }
 fitTabs(); addEventListener('resize',fitTabs); addEventListener('load',fitTabs); mq.addEventListener('change',fitTabs);
 setTimeout(fitTabs,500); setTimeout(fitTabs,2000);
 if(document.fonts){if(document.fonts.ready)document.fonts.ready.then(fitTabs); if(document.fonts.addEventListener)document.fonts.addEventListener('loadingdone',fitTabs);}
 // 5. notice: 3 lines + More/Less
 var n=document.querySelector('.notice');
 if(n&&!n.querySelector('.pf-ntxt')){
   var w=document.createElement('span'); w.className='pf-ntxt';
   while(n.firstChild)w.appendChild(n.firstChild); n.appendChild(w);
   var b=document.createElement('button'); b.type='button'; b.className='pf-more'; b.hidden=true; b.setAttribute('aria-expanded','false'); n.appendChild(b);
   var open=false;
   b.onclick=function(){open=!open; n.classList.toggle('pf-clamp',!open); b.textContent=open?T[1]:T[0]; b.setAttribute('aria-expanded',open); fit();};
   var clamp=function(){ if(!mq.matches){n.classList.remove('pf-clamp');b.hidden=true;return;}
     if(open)return; n.classList.add('pf-clamp'); b.textContent=T[0]; b.hidden=!(w.scrollHeight>w.clientHeight+2); };
   clamp(); setTimeout(clamp,800); mq.addEventListener('change',clamp); addEventListener('resize',clamp);
 }

 // 13. visible link back to the home page
 var by=document.querySelector('.topbar .byline');
 if(by&&!by.querySelector('.pf-home')){var hm=document.createElement('a');hm.href='/';hm.className='pf-home';hm.textContent='Church Maps';hm.lang='en';by.insertBefore(document.createTextNode(' \u00b7 '),by.firstChild);by.insertBefore(hm,by.firstChild);}
 // 12. list choice on a phone: bring the map (and its card) into view
 var mapBox=document.querySelector('.main'), card=document.getElementById('card'), fromList=0;
 document.addEventListener('click',function(e){var t=e.target&&e.target.closest&&e.target.closest('.side button, .side a, aside button');fromList=t?Date.now():0},true);
 if(card&&mapBox)new MutationObserver(function(){
   if(!mq.matches||!fromList||Date.now()-fromList>1500)return; fromList=0;
   setTimeout(function(){var r=mapBox.getBoundingClientRect(); if(r.top<-4||r.bottom>innerHeight+4)mapBox.scrollIntoView({block:'start',behavior:'smooth'})},60);
 }).observe(card,{childList:true,attributes:true,attributeFilter:['class','hidden','style']});

 // 14. small legend on the map while the full legend is closed (phones)
 var wl=document.getElementById('wlegend'), bl=document.getElementById('blegend'), mm=document.getElementById('mainmap')||document.querySelector('.main');
 if(wl&&bl&&mm&&!document.querySelector('.pf-mini')){
   var mini=document.createElement('button'); mini.type='button'; mini.className='pf-mini'; mini.hidden=true; mm.appendChild(mini);
   mini.onclick=function(){bl.click()};
   var syncMini=function(){
     var ramp=wl.querySelectorAll('.ramp > *'), h=wl.querySelector('h3 span'), ends=wl.querySelectorAll('.ends b');
     var show=mq.matches&&wl.hidden&&ramp.length>1&&!!h;
     if(show){
       var cols=[].map.call(ramp,function(r){return '<i style="background:'+(r.style.background||getComputedStyle(r).backgroundColor)+'"></i>'}).join('');
       var lo=ends[0]?ends[0].textContent:'', hi=ends[1]?ends[1].textContent:'';
       mini.innerHTML='<span class="pf-mt"></span><span class="pf-mr">'+cols+'</span><span class="pf-me"><span></span><span></span></span>';
       mini.querySelector('.pf-mt').textContent=h.textContent; var e2=mini.querySelectorAll('.pf-me span'); e2[0].textContent=lo; e2[1].textContent=hi;
       mini.title=bl.textContent.replace(/[\u25b4\u25be]/g,'').trim();
       var mbx=document.querySelector('.mapbtns'), M=mm.getBoundingClientRect(), B=mbx&&mbx.getBoundingClientRect();
       mini.style.bottom=(B&&B.height?Math.round(M.bottom-B.top+8):60)+'px';
     }
     mini.hidden=!show;
   };
   new MutationObserver(syncMini).observe(wl,{attributes:true,childList:true,subtree:true,characterData:true});
   mq.addEventListener('change',syncMini); addEventListener('resize',syncMini); setTimeout(syncMini,300); setTimeout(syncMini,1500); syncMini();
 }
 // 3. legend above the map buttons
 var main=document.querySelector('.main'), lg=document.querySelector('.wlegend'), mb=document.querySelector('.mapbtns');
 function fit(){
   if(!main||!lg||!mb)return;
   if(!mq.matches){lg.style.bottom='';lg.style.maxHeight='';return;}
   var M=main.getBoundingClientRect(), B=mb.getBoundingClientRect();
   if(!B.height)return;
   var bottom=Math.round(M.bottom-B.top+8);
   lg.style.bottom=bottom+'px';
   var zh=document.getElementById('zoomhint'), top=8;
   if(zh&&!zh.hidden&&zh.offsetHeight)top=zh.getBoundingClientRect().bottom-M.top+8;
   lg.style.maxHeight=Math.max(120,Math.round(M.height-bottom-top))+'px';
 }
 if(window.ResizeObserver){var ro=new ResizeObserver(fit); main&&ro.observe(main); mb&&ro.observe(mb);}
 var zh=document.getElementById('zoomhint'); if(zh)new MutationObserver(fit).observe(zh,{attributes:true});
 addEventListener('resize',fit); mq.addEventListener('change',fit); setTimeout(fit,300); setTimeout(fit,1500); fit();
})();
</script>"""

def patch(path):
    s = open(path, encoding='utf8').read()
    s = re.sub(r'<style id="phonefix">.*?</style>\s*', '', s, flags=re.S)
    s = re.sub(r'<script id="phonefix-js">.*?</script>\s*', '', s, flags=re.S)
    i = s.find('</head>')
    if i < 0: i = s.find('<body')
    if i < 0: i = s.find('<header')
    assert i > 0, path
    s = s[:i] + CSS + '\n' + s[i:]
    j = s.rfind('</body>'); assert j > 0, path
    s = s[:j] + JS + '\n' + s[j:]
    open(path, 'w', encoding='utf8').write(s)
    print('patched', path)

if __name__ == '__main__':
    for p in sys.argv[1:]:
        patch(p)
