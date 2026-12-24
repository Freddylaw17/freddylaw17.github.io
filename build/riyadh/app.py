# turn the Dubai app script into the Riyadh one; every replacement must match exactly once
import sys
src=open('/tmp/rxb/dubai_app.js').read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit('match %d (want %d): %s'%(n,count,old[:100]))
    src=src.replace(old,new)
def between(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i)
    src=src[:i]+new+src[j:]
NOTE_POP='2022 census total for Riyadh city (6,924,566, GASTAT, via citypopulation.de) shared out over the districts by the Kontur population grid (400 m hexagons, December 2026 release). A modelled estimate, not a district count'
between('const MEAS={','const PCT=',r"""const MEAS={none:['No colour (plain map)'],
 road:['Road distance to the nearest public church, km','km','From the middle of the district\'s residents to the nearest public church outside Saudi Arabia, along the OpenStreetMap road network and the King Fahd Causeway (one-way roads respected). For every district this is Sacred Heart Church in Manama, Bahrain. Crossing the causeway is an international border: a visa and an exit permit may be needed','Distance to church'],
 line:['Straight-line distance to the nearest public church, km','km','As the crow flies, from the middle of the district\'s residents to the nearest public church outside Saudi Arabia (the cathedral in Awali or the churches of Manama, Bahrain)','Distance to church'],
 pop:['Residents (2022 census, by district: estimate)','','"""+NOTE_POP+r"""','People'],
 dens:['Residents per km²','','Estimated residents divided by the land area of the district, including desert, wadi, industrial and airport land','People'],
 metro:['Distance to the nearest Riyadh Metro station, km','km','Straight line from the middle of the district\'s residents to the nearest of the station sites mapped on OpenStreetMap (the six-line Riyadh Metro, fully open since January 2025)','Transport'],
 met1:['Residents within 1 km of a Metro station','%','Share of the district\'s estimated residents (Kontur grid cells) whose cell centre is within 1 km of a Riyadh Metro station, straight line. Blank where fewer than 1,000 people live','Transport']};
""")
rep("const PCT=new Set(['chg15','chg20']),SURVEY=new Set();","const PCT=new Set(['met1']),SURVEY=new Set();")
rep("sort:'n',m:'road',","sort:'n',m:'road',")
rep("k=='men'?Math.round(v).toLocaleString():(k=='road'||k=='line'||k=='metro')?","(k=='road'||k=='line'||k=='metro')?")
rep("PCT.has(k)?(v>0?'+':'')+v.toFixed(1)+'%'","PCT.has(k)?v.toFixed(1)+'%'")
rep("$('#ntot').textContent=D.cong.length.toLocaleString();$('#nd').textContent=D.cong.filter(c=>c.ti=='d').length.toLocaleString();$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length.toLocaleString();",
    "$('#ntot').textContent=D.cong.length.toLocaleString();")
rep("const SGB=[[24.93,54.98],[25.36,55.62]];","const SGB=[[24.42,46.45],[25.05,47.0]],ABROAD=[[24.4,46.4],[29.5,51.7]];")
rep("minZoom:9,maxZoom:18,","minZoom:5,maxZoom:18,")
rep("maxBounds:[[24.3,54.5],[25.8,56.6]]","maxBounds:[[20.5,42.5],[32.5,55.5]]")
rep("'Data: Dubai Statistics Center (via citypopulation.de), Dubai Municipality community divisions, church websites, © OpenStreetMap contributors (ODbL)'",
    "'Data: GASTAT 2022 census (via citypopulation.de), Kontur population, Saudi National Address districts, Wikipedia, © OpenStreetMap contributors (ODbL)'")
rep("'<b>'+esc(n.n)+'</b>'+(S.m!='none'&&n.res","'<b>'+esc(n.n)+'</b> <span dir=\"rtl\" lang=\"ar\">'+esc(n.ar)+'</span>'+(S.m!='none'&&n.res")
rep("const PLACED={building:'at the church building, as mapped on OpenStreetMap.',compound:'approximate: inside its church compound, not at its own hall. Dots in a compound are spread a few metres apart so each can be tapped.',none:'not placed: its site is not confirmed in an open source.'};",
    "const PLACED={building:'at the church building, as mapped on OpenStreetMap.'};")
between("const SITES=[","const LY=D.lay;",r"""const SITES=[['Bahrain · 3 churches',26.16,50.56,'Bahrain','top'],['Qatar · 2 churches',25.2126,51.5227,'Qatar','bottom'],['Kuwait · 1 church',29.3639,47.9599,'Kuwait','right']];
const siteLayer=L.layerGroup(SITES.map(t=>{const m=L.circleMarker([t[1],t[2]],{radius:0,opacity:0,fillOpacity:0,interactive:false});
 const km=Math.min(...D.cong.filter(c=>c.b==t[3]).map(c=>c.km));m.bindTooltip(esc(t[0])+' · '+km+' km',{permanent:true,direction:t[4],offset:t[4]=='top'?[0,-8]:t[4]=='bottom'?[0,8]:[10,0],className:'sitelab',interactive:true});
 m.on('add',()=>{const el=m.getTooltip().getElement();if(el){el.style.pointerEvents='auto';el.onclick=ev=>{ev.stopPropagation();map.setView([t[1],t[2]],13)}}});return m}));
const lineLayer=L.layerGroup(SITES.map(t=>{const km=Math.min(...D.cong.filter(c=>c.b==t[3]).map(c=>c.km));return L.polyline([D.centre,[t[1],t[2]]],{color:'#3b2a8c',weight:2,dashArray:'6 6',opacity:.8,interactive:false})}));
function siteZ(){const z=map.getZoom();if(z<9.5){if(!map.hasLayer(siteLayer))siteLayer.addTo(map);if(!map.hasLayer(lineLayer))lineLayer.addTo(map)}else{if(map.hasLayer(siteLayer))map.removeLayer(siteLayer);if(map.hasLayer(lineLayer))map.removeLayer(lineLayer)}}
function abroad(){map.fitBounds(ABROAD,{paddingTopLeft:[SMALL?20:330,50],paddingBottomRight:[SMALL?110:150,SMALL?110:40]})}
""")
rep("$('#xst').value=='ada'&&!s[4])return;const p=P([s[1],s[0]]),z=map.getZoom();","$('#xst').value=='ada'&&!s[4])return;const p=P([s[1],s[0]]),z=map.getZoom();")
rep("(S.unit=='bor'?'Sectors: ':'Communities: ')","(S.unit=='bor'?'Sectors: ':'Districts: ')")
rep("g.fillText('Dubai Churches and Dubai Data',x0+10,y0+20);","g.fillText('Riyadh Data and the Nearest Churches',x0+10,y0+20);")
rep("' churches with a source · ':'')+'churchmaps.org/dubai · data '","' public churches abroad with a source · ':'')+'churchmaps.org/riyadh · data '")
rep("a.download='dubai_church_map.png'","a.download='riyadh_church_map.png'")
rep("function fit(){map.fitBounds(SMALL?[[24.99,55.06],[25.31,55.45]]:SGB,","function fit(){map.fitBounds(SMALL?[[24.45,46.5],[25.0,46.98]]:ntaLayer.getBounds(),")
rep("(c.n+' '+c.a+' '+c.nt+' '+c.b+' '+c.site+' '+c.t+' '+c.fm+' '+c.L.join(' '))","(c.n+' '+c.a+' '+c.b+' '+c.t+' '+c.fm)")
rep("$('#count').textContent=(any?F.length.toLocaleString()+' of '+D.cong.length.toLocaleString():'All '+D.cong.length.toLocaleString())+' churches shown';",
    "$('#count').textContent=(any?F.length.toLocaleString()+' of '+D.cong.length.toLocaleString():'All '+D.cong.length.toLocaleString())+' public churches abroad';")
rep("<span>'+esc(c.fm)+' · '+esc(c.site||'not placed')+'</span></span><span class=\"r\">'+(c.ti=='d'?'building':'congregation')+'</span>'",
    "<span>'+esc(c.fm)+' · '+esc(c.a)+'</span></span><span class=\"r\">'+c.km+' km</span>'")
rep("L2.innerHTML='<p class=\"pad hint\">No church shown here matches. It may simply not be collected yet.</p>'","L2.innerHTML='<p class=\"pad hint\">No church in this list matches.</p>'")
rep("+NT.filter(n=>n.res).length+' communities</button>","+NT.filter(n=>n.res).length+' districts</button>")
rep("'Eight equal groups of communities.':'Sector figures are residents-weighted means of their communities.'","'Eight equal groups of districts.':'Sector figures are residents-weighted means of their districts.'")
rep("' communities in the highest quarter on both. Across '+Q2.P.length+' communities the two '","' districts in the highest quarter on both. Across '+Q2.P.length+' districts the two '")
rep("+'<div class=\"hint\">Left to right: the first measure. Bottom to top: the second. This compares areas, not people.</div>'","+'<div class=\"hint\">Left to right: the first measure. Bottom to top: the second. This compares areas, not people.</div>'")
rep("scopeNote()+(S.cc&&S.unit=='nta'?'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> communities in the top fifth of the distance gap under the main method and all four variants (Findings). A place to look, not proof that no one there is served.</div>':'')+keys","scopeNote()+keys")
rep("aria-label=\"Each dot is a community:","aria-label=\"Each dot is a district:")
# church card
between("function openCong(c,fly){","function refLine(n){",r"""function openCong(c,fly){S.sel=c.id;const nr=near(c);
  $('#card').innerHTML='<button class="x" aria-label="Close">×</button><div class="tag"><i style="background:'+DEN[c.g][1]+'"></i>'+esc(c.fm)+' · '+esc(c.b)+'</div><h2>'+esc(c.n)+'</h2>'+
  '<div class="acts" data-track-links>'+(c.w?'<a class="p" href="'+esc(c.w)+'" target="_blank" rel="noopener">Website</a>':'')+'</div>'+
  '<dl><dt>Kind</dt><dd>a public church building outside Saudi Arabia</dd><dt>Tradition</dt><dd>'+esc(c.t)+'</dd><dt>Where</dt><dd>'+esc(c.a)+'</dd><dt>From Riyadh</dt><dd>'+c.km+' km in a straight line from the middle of Riyadh\u2019s residents'+(c.id=='BH2'?'; about '+Math.round(medOf('road'))+' km by road from the middle Riyadh district':'')+'</dd>'+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd>'+(c.note?'<dt>Notes</dt><dd>'+esc(c.note)+'</dd>':'')+
  '<dt>Sources</dt><dd>'+c.src.map((u,i)=>'<a href="'+esc(u)+'" target="_blank" rel="noopener">'+esc(u.replace(/^https?:\/\/(www\.)?/,'').replace(/\/.*$/,''))+'</a>').join(' · ')+'</dd></dl>'+
  '<div class="acts"><a href="https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform?usp=pp_url&entry.548406283='+encodeURIComponent('Riyadh')+'&entry.1441570265='+encodeURIComponent(c.id)+'&entry.1167848096='+encodeURIComponent(c.n)+'" target="_blank" rel="noopener">Report a correction</a></div>'+
  (nr.length?'<h3>Nearest other churches on this map</h3><ul>'+nr.map(([d,o])=>'<li><button data-c="'+o.id+'">'+esc(o.n)+' <small>'+esc(o.fm)+' · '+(d<1000?Math.round(d/10)*10+' m':(d/1000).toFixed(1)+' km')+'</small></button></li>').join('')+'</ul>':'')+
  '<div class="ednote">Only public church buildings outside Saudi Arabia are listed. This map never shows private or unofficial Christian gatherings in Saudi Arabia, and asks readers not to send any.</div>';
  $('#card').hidden=false;document.dispatchEvent(new CustomEvent('cm:church',{detail:{name:c.n}}));if(S.view!='map')setView('map');if(fly&&c.la!=null)map.flyTo([c.la,c.lo],Math.max(map.getZoom(),15),{duration:.8});render();$('#card').focus({preventScroll:true})}
""")
rep("' in the middle Dubai community')","' in the middle Riyadh district')")
between("function openNta(n,l){","$('#card').addEventListener('click'",r"""function openNta(n,l){S.sel=null;
  $('#card').innerHTML='<button class="x" aria-label="Close">×</button><div class="tag">District · '+esc(n.b)+' sector</div><h2>'+esc(n.n)+' <span dir="rtl" lang="ar" style="font-weight:500">'+esc(n.ar)+'</span></h2>'+refLine(n)+
  (n.res?'<dl><dt>Residents (estimate)</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['dens'])+'<dt>Area</dt><dd>'+n.km2.toLocaleString()+' km²</dd></dl>'+
   '<h3>Distance to a public church</h3><dl><dt>Nearest by road</dt><dd>'+esc(n.site)+'</dd>'+ntaRows(n,['road','line'])+'</dl>'+
   '<h3>Transport</h3><dl>'+ntaRows(n,['metro','met1'])+'</dl>'+
   '<div class="acts"><button id="zoomnta">Zoom to this district</button></div>'+
   '<h3>Churches here: none</h3><p class="hint">Saudi Arabia has no public church building. The nearest are in Bahrain, Qatar and Kuwait, about 400 to 550 km away. This map does not show, and does not try to find, private Christian gatherings.</p>'+
   '<div class="ednote">No figures on religion, nationality or income are published for Riyadh\u2019s districts, so none are shown or estimated. Resident numbers are a modelled estimate (Method).</div>':'<p>Few or no residents (fewer than 100 estimated): desert, wadi, industrial, airport or reserve land.</p>');
  $('#card').hidden=false;const z=$('#zoomnta');if(z)z.onclick=()=>map.fitBounds(l.getBounds(),{padding:[30,30]});render();$('#card').focus({preventScroll:true})}
""")
# table + csv
rep("const cols=[['n','Church'],['g','Family'],['t','Tradition'],['ti','Kind'],['site','Compound'],['b','Sector'],['nt','Community'],['p','Placed']];\n  const v=(c,k)=>k=='g'?c.fm:k=='ti'?(c.ti=='d'?'church building':'congregation'):c[k]||'';",
    "const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Country'],['a','Where'],['km','Straight-line km from Riyadh']];\n  const v=(c,k)=>k=='g'?c.fm:k=='km'?String(c.km):c[k]||'';")
rep("$('#tcount').textContent=rows.length.toLocaleString()+' churches';","$('#tcount').textContent=rows.length.toLocaleString()+' public churches outside Saudi Arabia (none in Riyadh)';")
rep("const h=['name','family','tradition','kind','meets_in','compound','where','sector','community','languages','placed','website','sources','latitude','longitude'];",
    "const h=['name','family','tradition','country','where','straight_km_from_riyadh','website','sources','latitude','longitude'];")
rep("[c.n,c.fm,c.t,c.ti=='d'?'church building':'congregation',c.host,c.site,c.a,c.b,c.nt,c.L.join('; '),c.p,c.w,c.src.join(' '),c.la,c.lo]","[c.n,c.fm,c.t,c.b,c.a,c.km,c.w,c.src.join(' '),c.la,c.lo]")
rep("a.download='dubai_churches.csv'","a.download='riyadh_nearest_churches_abroad.csv'")
src=src.replace("\\u2019","’")
# findings + about from separate file
between("function findings(){","/* ---------- views, panels",open('/tmp/rxb/find_about.js').read()+"\n")
rep("$('#xst').options[1].textContent='All '+LY.st.length+' stations (Metro, Blue Line under construction, tram)';$('#xst').options[2].textContent='Open Metro stations only ('+LY.st.filter(s=>s[4]).length+')';",
    "$('#xst').options[1].textContent='All '+LY.st.length+' Metro station sites';$('#xst').options[2].textContent='Open Metro stations only ('+LY.st.filter(s=>s[4]).length+')';$('#babroad').onclick=abroad;")
rep("$('#abouthead').textContent='About this list: '+D.cong.length.toLocaleString()+' Dubai churches with a source';","$('#abouthead').textContent='No public church in Riyadh: the '+D.cong.length+' nearest public churches abroad';")
rep("if(['d','s'].includes(p.get('t')))S.tier=p.get('t');","")
open('/tmp/rx/app.js','w').write(src)
print('ok',len(src))
