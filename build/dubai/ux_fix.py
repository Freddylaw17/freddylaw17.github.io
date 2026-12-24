"""Phone UX fixes for dubai/index.html (run after page.py). Each replacement must match exactly once."""
import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b):
    global s
    n=s.count(a); assert n==1,(n,a[:80]); s=s.replace(a,b)
# 1 version badge never splits
rep('.title .pv{font:600 11px var(--f-body);','.title .pv{white-space:nowrap;font:600 11px var(--f-body);')
# 2 card above Leaflet zoom/attribution controls
rep('overflow:auto;padding:18px 20px}','overflow:auto;padding:18px 20px} .card{z-index:1100}')
# 3 phone: one row of map buttons, legend sits above them and scrolls
rep('.notice{padding:7px 12px}\n}','.notice{padding:7px 12px}\n.mapbtns{flex-wrap:nowrap;gap:6px}.mapbtns .pill{padding:7px 11px;font-size:13px}.wlegend{bottom:84px;max-height:calc(100% - 150px);overflow:auto} .sitelab{font-size:12px} }\n.sitelab{background:var(--panel);border:1.5px solid var(--ink);border-radius:999px;padding:3px 9px;font-weight:700;font-size:13px;box-shadow:var(--shadow);cursor:pointer;white-space:nowrap}.sitelab:before{display:none}\n.pick{list-style:none;margin:0;padding:0;min-width:200px}.pick button{display:block;width:100%;text-align:left;border:0;border-bottom:1px solid var(--line);background:none;padding:8px 2px;font-weight:600;color:var(--accent);cursor:pointer;font-size:14px}.pick small{display:block;color:var(--muted);font-weight:400}')
# 4 only 14 churches: always show them, no zoom hint
rep("function ptsVisible(){return S.pts=='none'?false:S.pts=='all'||S.force||S.m=='none'||map.getZoom()>=11}","function ptsVisible(){return S.pts!='none'}")
# 5 phone start view shows both compounds and the built-up city
rep("minZoom:10,maxZoom:18","minZoom:9,maxZoom:18")
rep("function fit(){map.fitBounds(SGB,","function fit(){map.fitBounds(SMALL?[[24.99,55.06],[25.31,55.45]]:SGB,")
# 6 churches in one compound sit within ~100 m: a tap lists every church near the tap; compound labels zoom in
rep("c.mk.on('click',e=>{L.DomEvent.stopPropagation(e);openCong(c)})","c.mk.on('click',e=>{L.DomEvent.stopPropagation(e);pickCong(c)})")
rep("const LY=D.lay;","""function pickCong(c){const P=map.latLngToContainerPoint([c.la,c.lo]);const near=F.filter(x=>x.mk&&map.hasLayer(x.mk)&&map.latLngToContainerPoint([x.la,x.lo]).distanceTo(P)<=16);
 map.eachLayer(l=>{if(l.getTooltip&&l.getTooltip()&&!l.getTooltip().options.permanent)l.closeTooltip()});
 if(near.length<2){openCong(c);return}
 const ul=document.createElement('ul');ul.className='pick';near.forEach(x=>{const li=document.createElement('li'),b=document.createElement('button');b.innerHTML=esc(x.n)+'<small>'+esc(x.fm)+' · '+(x.ti=='d'?'building':'congregation')+'</small>';b.onclick=()=>{map.closePopup();openCong(x)};li.appendChild(b);ul.appendChild(li)});
 L.popup({maxWidth:280,autoPanPadding:[20,20]}).setLatLng([c.la,c.lo]).setContent(ul).openOn(map)}
const SITES=[['Oud Metha compound',25.2398,55.3164,'Oud Metha church compound','left'],['Jebel Ali Churches Complex',25.02625,55.114,'Jebel Ali Churches Complex','right']];
const siteLayer=L.layerGroup(SITES.map(t=>{const n=D.cong.filter(c=>c.site==t[3]).length;const m=L.circleMarker([t[1],t[2]],{radius:0,opacity:0,fillOpacity:0,interactive:false});
 m.bindTooltip(esc(t[0])+' · '+n,{permanent:true,direction:t[4],offset:[t[4]=='left'?-10:10,0],className:'sitelab',interactive:true});
 m.on('add',()=>{const el=m.getTooltip().getElement();if(el){el.style.pointerEvents='auto';el.onclick=ev=>{ev.stopPropagation();map.setView([t[1],t[2]],17)}}});return m}));
function siteZ(){if(map.getZoom()<15){if(!map.hasLayer(siteLayer))siteLayer.addTo(map)}else if(map.hasLayer(siteLayer))map.removeLayer(siteLayer)}
const LY=D.lay;""")
rep("map.on('zoomend',()=>{drawPts();","map.on('zoomend',()=>{siteZ();drawPts();")
rep("const SMALL=matchMedia('(max-width:860px)').matches;","const SMALL=matchMedia('(max-width:860px)').matches;setTimeout(siteZ,0);")
open(p,'w').write(s); print('ok')
