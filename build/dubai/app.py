# turn the Singapore app script into the Dubai one; every replacement must match exactly once
import re,sys
src=open('/tmp/dx/site/app_sg.js').read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit('match %d (want %d): %s'%(n,count,old[:100]))
    src=src.replace(old,new)
def between(a,b,new,inclusive_b=False):
    global src
    i=src.index(a);j=src.index(b,i)
    if inclusive_b: j+=len(b)
    src=src[:i]+new+src[j:]
NOTE_POP='Dubai Statistics Center, population estimates by community, end of 2023 (republished by citypopulation.de)'
between('const MEAS={','const PCT=',r"""const MEAS={none:['No colour (plain map)'],
 road:['Road distance to the nearest church site, km','km','From the middle of the community\'s buildings to the Oud Metha or Jebel Ali church compound, whichever is nearer, along the OpenStreetMap road network (one-way streets respected). Worship is allowed only on licensed sites, so this is the trip most churchgoers make','Churches and access'],
 gap:['Distance gap (0–100): residents far from a church site','','Two parts, each ranked 0–100 across the communities with 1,000 or more residents, then averaged: residents, and road distance to the nearest church site. Higher = more people living further away. Tap a community for its rank range','Churches and access'],
 line:['Straight-line distance to the nearest church site, km','km','As the crow flies, from the middle of the community\'s buildings','Churches and access'],
 metro:['Distance to the nearest open Metro station, km','km','Straight line from the middle of the community\'s buildings to the nearest Red or Green Line station (OpenStreetMap). Oud Metha and Dubai Healthcare City stations are next to the Oud Metha compound','Churches and access'],
 pop:['Residents (end of 2023)','','"""+NOTE_POP+r"""','People'],
 dens:['Residents per km²','','Residents at the end of 2023 divided by the land area of the community, including industrial, desert and park land','People'],
 men:['Men per 100 women','','Dubai Statistics Center, 2022 estimate (citypopulation.de). Very high values mark worker accommodation, where men live without their families. Blank where fewer than 500 people lived','People'],
 chg15:['Residents, change 2015–2023','%','Dubai Statistics Center estimates for 2015 and 2023. Blank where fewer than 1,000 lived there in 2015','Growth'],
 chg20:['Residents, change 2020–2023','%','Dubai Statistics Center estimates for 2020 and 2023. Blank where fewer than 1,000 lived there in 2020','Growth']};
""")
rep("const PCT=new Set(['beyond','chr','cath','norel','chrpa','bud','isl','hin','u15','o65','chi','mal','ind','oth','hdb12','noemp','uni','en','zh','dia','ms','ta','hdb','condo','landed','chg']),SURVEY=new Set();",
    "const PCT=new Set(['chg15','chg20']),SURVEY=new Set();")
rep("const S={view:'map',tier:'',den:'',bor:'',lang:'',prec:'',q:'',sort:'n',m:'gap',","const S={view:'map',tier:'',den:'',bor:'',lang:'',prec:'',q:'',sort:'n',m:'road',")
between('const fmt=(k,v)=>','\nconst NT=',r"""const fmt=(k,v)=>v==null?'no figure':k=='pop'?Math.round(v).toLocaleString():k=='dens'?Math.round(v).toLocaleString():k=='men'?Math.round(v).toLocaleString():(k=='road'||k=='line'||k=='metro')?(v<10?v.toFixed(1):Math.round(v).toLocaleString())+' km':k=='gap'?v.toFixed(1):PCT.has(k)?(v>0?'+':'')+v.toFixed(1)+'%':v.toFixed(1);""")
rep("const SGB=[[1.235,103.61],[1.475,104.04]];","const SGB=[[24.93,54.98],[25.36,55.62]];")
rep("maxBounds:[[1.0,103.3],[1.7,104.35]]","maxBounds:[[24.3,54.5],[25.8,56.6]]")
rep("map.attributionControl.addAttribution('Data: Singapore Department of Statistics, URA, HDB, LTA, MOE (data.gov.sg, Singapore Open Data Licence), Commissioner of Charities, © OpenStreetMap contributors (ODbL)');",
    "map.attributionControl.addAttribution('Data: Dubai Statistics Center (via citypopulation.de), Dubai Municipality community divisions, church websites, © OpenStreetMap contributors (ODbL)');")
between("const PLACED={","const ptLayer",r"""const PLACED={building:'at the church building, as mapped on OpenStreetMap.',compound:'approximate: inside its church compound, not at its own hall. Dots in a compound are spread a few metres apart so each can be tapped.',none:'not placed: its site is not confirmed in an open source.'};
""")
rep("'</b><br>'+(sem?'Theological college, seminary or Bible school; a registered charity':esc(s[4])+' school · '+esc(s[5])+'<br>'+esc(SCG[s[3]])+' by its name and history')+'<br>Postcode '+esc(s[6])","'</b>'")
rep("[['#fd','Family'],['#ft','Evidence'],['#fb','Planning area'],['#fl','Language'],['#fp','Placed']]","[['#fd','Family'],['#ft','Kind'],['#fb','Sector'],['#fl','Language'],['#fp','Placed']]")
rep("(S.unit=='bor'?'Planning areas: ':'Subzones: ')","(S.unit=='bor'?'Sectors: ':'Communities: ')")
rep("g.fillText('Singapore Churches and Singapore Data',x0+10,y0+20)","g.fillText('Dubai Churches and Dubai Data',x0+10,y0+20)")
rep("'churchmaps.org/singapore · data '","'churchmaps.org/dubai · data '")
rep("a.download='singapore_church_map.png'","a.download='dubai_church_map.png'")
rep("function ptsVisible(){return S.pts=='none'?false:S.pts=='all'||S.force||S.m=='none'||map.getZoom()>=12}","function ptsVisible(){return S.pts=='none'?false:S.pts=='all'||S.force||S.m=='none'||map.getZoom()>=11}")
rep("'</span></span><span class=\"r\">'+(c.ti=='d'?'register':'OpenStreetMap')+'</span>'","'</span></span><span class=\"r\">'+(c.ti=='d'?'building':'congregation')+'</span>'")
rep("esc(c.fm)+' · '+esc(c.nt||'not placed')+(c.b?', '+esc(c.b):'')","esc(c.fm)+' · '+esc(c.site||'not placed')")
rep("'<span><i style=\"background:#fff;border-color:#17192a\"></i>MRT or LRT station</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>Metro or tram station</span>'")
rep("NT.filter(n=>n.res).length+' subzones</button>","NT.filter(n=>n.res).length+' communities</button>")
rep("BORO.length+' planning areas</button>","BORO.length+' sectors</button>")
rep("(S.unit=='nta'?'Eight equal groups of subzones.':'Planning-area figures are residents-weighted means of their subzones.')","(S.unit=='nta'?'Eight equal groups of communities.':'Sector figures are residents-weighted means of their communities.')")
rep("'+(S.unit!='nta'?' (subzones only)':'')+'","'+(S.unit!='nta'?' (communities only)':'')+'")
rep("Dark outline: the '+Q2.hi.size+' subzones in the highest quarter on both. Across '+Q2.P.length+' subzones the two","Dark outline: the '+Q2.hi.size+' communities in the highest quarter on both. Across '+Q2.P.length+' communities the two")
rep("'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> subzones in the top fifth of the Gap Index under at least 95% of 1,000 random weightings of its four parts. A place to look, not proof of a gap.</div>'",
    "'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> communities in the top fifth of the distance gap under the main method and all four variants (Findings). A place to look, not proof that no one there is served.</div>'")
rep("aria-label=\"Each dot is a subzone: first measure","aria-label=\"Each dot is a community: first measure")
rep("/* ---------- planning-area figures (residents-weighted mean of subzone values) */","/* ---------- sector figures (residents-weighted mean of community values) */")
# cards
between("function ntaRows(n,ks){","function openCong(",r"""function ntaRows(n,ks){return (ks||['road','pop','men','chg15']).map(k=>{const a=n.m[k];if(!a||a[0]==null)return'';return '<dt>'+esc(MEAS[k][0])+'</dt><dd>'+fmt(k,a[0])+(a[2]?'':' (too few residents)')+'</dd>'}).join('')}
""")
between("function openCong(c,fly){","function refLine(",r"""function openCong(c,fly){S.sel=c.id;const n=ntaByName[c.nt];const nr=near(c);
  $('#card').innerHTML='<button class="x" aria-label="Close">×</button><div class="tag"><i style="background:'+DEN[c.g][1]+'"></i>'+esc(c.fm)+'</div><h2>'+esc(c.n)+'</h2>'+
  '<div class="acts" data-track-links>'+(c.w?'<a class="p" href="'+esc(c.w)+'" target="_blank" rel="noopener">Website</a>':'')+(c.la!=null?'<a href="https://www.google.com/maps/dir/?api=1&destination='+c.la+','+c.lo+'" target="_blank" rel="noopener">Directions</a>':'')+'</div>'+
  '<dl><dt>Kind</dt><dd>'+(c.ti=='d'?'a church building on a licensed church site':'a congregation that meets in '+esc(c.host||c.site))+'</dd><dt>Tradition</dt><dd>'+esc(c.t)+'</dd><dt>Where</dt><dd>'+esc(c.a)+'</dd><dt>Community</dt><dd>'+(c.nt?esc(c.nt)+', '+esc(c.b)+' sector':'not placed')+'</dd>'+
  (c.L.length?'<dt>Languages of worship</dt><dd>'+c.L.map(esc).join(', ')+'</dd>':'')+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd>'+(c.note?'<dt>Notes</dt><dd>'+esc(c.note)+'</dd>':'')+
  '<dt>Sources</dt><dd>'+c.src.map((u,i)=>'<a href="'+esc(u)+'" target="_blank" rel="noopener">'+esc(u.replace(/^https?:\/\/(www\.)?/,'').replace(/\/.*$/,''))+'</a>').join(' · ')+'</dd></dl>'+
  '<div class="acts"><a href="https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform?usp=pp_url&entry.548406283='+encodeURIComponent('Dubai')+'&entry.1441570265='+encodeURIComponent(c.id)+'&entry.1167848096='+encodeURIComponent(c.n)+'" target="_blank" rel="noopener">Report a correction</a></div>'+
  (n&&n.res?'<h3>Its community: '+esc(n.n)+'</h3><dl>'+ntaRows(n,['pop','men','chg15'])+'</dl>':'')+
  (nr.length?'<h3>Nearest churches shown</h3><ul>'+nr.map(([d,o])=>'<li><button data-c="'+o.id+'">'+esc(o.n)+' <small>'+esc(o.fm)+' · '+(d<1000?Math.round(d/10)*10+' m':(d/1000).toFixed(1)+' km')+'</small></button></li>').join('')+'</ul>':'')+
  '<div class="ednote">Attendance and finances are not shown: they are not published, and this map does not estimate them. Service times change; check the church\u2019s own website.</div>';
  $('#card').hidden=false;document.dispatchEvent(new CustomEvent('cm:church',{detail:{name:c.n}}));if(S.view!='map')setView('map');if(fly&&c.la!=null)map.flyTo([c.la,c.lo],Math.max(map.getZoom(),16),{duration:.6});if(c.la!=null)S.force=true;render();$('#card').focus({preventScroll:true})}
""")
rep("' in the middle Singapore subzone'","' in the middle Dubai community'")
between("function openNta(n,l){","$('#card').addEventListener",r"""function openNta(n,l){S.sel=null;const here=D.cong.filter(c=>c.nt==n.n&&c.b==n.b);
  const gr=n.gr,NG=D.gap.n;
  $('#card').innerHTML='<button class="x" aria-label="Close">×</button><div class="tag">Community '+n.code+' · '+esc(n.b)+' sector</div><h2>'+esc(n.n)+'</h2>'+refLine(n)+
  (n.res?'<dl><dt>Residents, end of 2023</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Earlier estimates</dt><dd>'+[['2010',n.p10],['2015',n.p15],['2020',n.p20]].map(([y,v])=>y+': '+(v==null?'–':Math.round(v).toLocaleString())).join(' · ')+'</dd>'+ntaRows(n,['chg15','chg20','dens','men'])+(n.mn!=null?'<dt>Men and women, 2022</dt><dd>'+n.mn.toLocaleString()+' men · '+n.wn.toLocaleString()+' women</dd>':'')+'</dl>'+
   '<h3>Getting to church</h3><dl><dt>Nearest church site</dt><dd>'+esc(n.site||'–')+'</dd>'+ntaRows(n,['road','line','metro'])+'</dl>'+
   (gr?'<h3>Distance gap</h3><dl><dt>Score</dt><dd>'+n.m.gap[0].toFixed(1)+' of 100</dd><dt>Rank</dt><dd>'+gr[0]+' of '+NG+' (1 = most residents furthest away)</dd><dt>Rank range</dt><dd>'+gr[1]+'–'+gr[2]+' across the main method and four variants</dd><dt>Parts (0–100)</dt><dd>road distance '+gr[3][0]+' · residents '+gr[3][1]+'</dd>'+(n.cc=='l'?'<dt>Robust</dt><dd>in the top fifth under every variant</dd>':'')+'</dl>':'')+
   '<div class="acts"><button id="zoomnta">Zoom to this community</button></div>'+
   '<h3>Churches here: '+here.length+'</h3>'+(here.length?'<ul>'+here.map(o=>'<li><button data-c="'+o.id+'">'+esc(o.n)+' <small>'+esc(o.fm)+'</small></button></li>').join('')+'</ul>':'<p class="hint">Churches in Dubai meet only on licensed sites, all of them in two compounds on this map. Christians here travel to one of them, or meet in ways this map does not record.</p>')+
   '<div class="ednote">No figures on religion, nationality or income are published for Dubai\u2019s communities, so none are shown or estimated. Population figures are Dubai Statistics Center estimates.</div>':'<p>Few or no residents (fewer than 100 at the end of 2023): port, industrial, airport, desert or reserve land.</p>');
  $('#card').hidden=false;const z=$('#zoomnta');if(z)z.onclick=()=>map.fitBounds(l.getBounds(),{padding:[30,30]});render();$('#card').focus({preventScroll:true})}
""")
# table + csv
rep("const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Planning area'],['nt','Subzone'],['a','Address'],['ti','Evidence'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['t','Tradition'],['ti','Kind'],['site','Compound'],['b','Sector'],['nt','Community'],['p','Placed']];")
rep("const v=(c,k)=>k=='g'?c.fm:k=='ti'?(c.ti=='d'?'charity register':'OpenStreetMap only'):c[k]||'';","const v=(c,k)=>k=='g'?c.fm:k=='ti'?(c.ti=='d'?'church building':'congregation'):c[k]||'';")
between("function csv(){","function dl(){",r"""function csv(){const h=['name','family','tradition','kind','meets_in','compound','where','sector','community','languages','placed','website','sources','latitude','longitude'];const q=s=>'"'+String(s??'').replace(/"/g,'""')+'"';
  return [h.join(',')].concat(sorted().map(c=>[c.n,c.fm,c.t,c.ti=='d'?'church building':'congregation',c.host,c.site,c.a,c.b,c.nt,c.L.join('; '),c.p,c.w,c.src.join(' '),c.la,c.lo].map(q).join(','))).join('\n')}
""")
rep("a.download='singapore_churches.csv'","a.download='dubai_churches.csv'")
rep("function sorted(){const k=S.sort;return F.slice().sort((a,b)=>(k=='g'?a.fm.localeCompare(b.fm):String(a[k]).localeCompare(String(b[k])))||a.n.localeCompare(b.n))}","function sorted(){const k=S.sort;return F.slice().sort((a,b)=>(k=='g'?a.fm.localeCompare(b.fm):String(a[k]||'~').localeCompare(String(b[k]||'~')))||a.n.localeCompare(b.n))}")
rep("if(S.q){const q=S.q.toLowerCase();if(!(c.n+' '+(c.nl||'')+' '+c.a+' '+c.nt+' '+c.b+' '+c.z+' '+c.dn+' '+c.fm+' '+c.L.join(' ')).toLowerCase().includes(q))return false}","if(S.q){const q=S.q.toLowerCase();if(!(c.n+' '+c.a+' '+c.nt+' '+c.b+' '+c.site+' '+c.t+' '+c.fm+' '+c.L.join(' ')).toLowerCase().includes(q))return false}")
# findings + about from separate file
FA=open('/tmp/dx/b/find_about.js').read()
between("function findings(){","\n/* ---------- views",FA)
rep("$('#xst').options[1].textContent='All '+LY.st.length+' stations';$('#xst').options[2].textContent='MRT stations only ('+LY.st.filter(s=>s[4]).length+')';",
    "$('#xst').options[1].textContent='All '+LY.st.length+' stations (Metro, Blue Line under construction, tram)';$('#xst').options[2].textContent='Open Metro stations only ('+LY.st.filter(s=>s[4]).length+')';")
i=src.index("$('#xnh').options[1].textContent=");j=src.index(";",src.index("o[6].textContent=",i))
j=src.index('}',j)+1
src=src[:i]+"$('#xnh').onchange=()=>{};$('#xsc').onchange=()=>{};"+src[j:]
rep("if(S.m!='gap')p.set('m',S.m)","if(S.m!='road')p.set('m',S.m)")
rep("' Singapore churches with a source'","' Dubai churches with a source'")
src=src[:src.index('\n</script>')]
rep("bindTooltip('<b>HDB '+esc(s[2])","bindTooltip('<b>'+esc(s[2])")
rep("HDB block under construction</span>","new building</span>")
# leftovers
for bad in ['Singapore','HDB','subzone','Subzone','planning area','Planning area','MRT','charity register']:
    for m in re.finditer(bad,src): print('left:',bad,'|',src[max(0,m.start()-80):m.start()+60].replace('\n',' '))
open('/tmp/dx/site/app.js','w').write(src);print('app ok',len(src))
