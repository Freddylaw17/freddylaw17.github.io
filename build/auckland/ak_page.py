# Build auckland/index.html from the live Dublin page (same Toronto/London layout, app and phone fix), with Auckland
# text, data and layers. English only. Then write the downloads.
import json,sys,re,os,csv
R='/home/user/site/'
src=open(R+'dublin/index.html').read()
D=json.load(open('/tmp/akl/work/D.json'))
# evidence tiers: d = denomination list or Charities Register, s = map data only (OpenStreetMap / Overture)
EVN={'osm':'OpenStreetMap','ov':'Overture Maps','osm+ov':'OpenStreetMap and Overture Maps','':''}
for c in D['cong']:
    c['ti']='d' if c['ti'] in('d','c') else 's'
    c['ev']=EVN.get(c['ev'],c['ev'])
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=N-ND
NALL=len(D['nta']['features']);NB=len(D['boro']);NG=D['gap']['n']
POP=sum(f['properties']['m']['pop'][0] for f in D['nta']['features'])
RATE=1e4*N/POP
VER='1.0';DATE='23 December 2026';ISO='2026-12-23'
b0=src.index('<body');b1=src.index('<script>/* @preserve')
body=src[b0:b1]
i=src.index('\nconst D=');j=src.index(';\n',i);k=src.index('</script>',j)
app=src[j+2:k]
li=src.index('<script>/* @preserve');lj=src.index('</script>',li)+9
leaflet=src[li:lj]
style=src[src.index('<style'):b0]
def rep(s,old,new,cnt=1):
    n=s.count(old)
    if n!=cnt: sys.exit('match %d (want %d): %s'%(n,cnt,old[:160]))
    return s.replace(old,new)
def cut(s,a,b,new,inc_b=True):
    x=s.index(a);y=s.index(b,x)+(len(b) if inc_b else 0)
    return s[:x]+new+s[y:]
def generic(s):
    for a,b in [('electoral divisions','statistical areas'),('electoral division','statistical area'),('Electoral divisions','Statistical areas'),('Electoral division','Statistical area'),
                ('local authority areas','local board areas'),('Local authorities','Local boards'),('local authorities','local boards'),('Local authority','Local board'),('local authority','local board'),
                ('Census 2022','2023 Census'),('Dublin','Auckland')]:
        s=s.replace(a,b)
    return s
# ---------------- body
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Auckland Churches and Auckland Data</h1><p>A free, open map of {N:,} churches with a public source across the Auckland Region: {NALL} Stats NZ statistical areas (SA2) in Auckland Council's {NB} local board areas, {POP:,} residents at the 2023 Census. {ND:,} churches come from the Catholic Diocese of Auckland and Anglican Diocese of Auckland church lists or the Charities Register, and {NS:,} from OpenStreetMap and Overture Maps only. That is {RATE:.2f} churches per 10,000 residents. Each area has 2023 Census religion, ethnicity, birthplace, languages, household crowding, social housing, the NZDep2023 deprivation index, population growth since 2018, walking access to the nearest church and a Church Presence Gap Index. It is a sourced directory with stated gaps, not a census of churches. Mainstream churches only; Seventh-day Adventists are included. <a href="facts/">Key facts</a> · <a href="churches/">list of churches</a> · <a href="data/auckland_churches.csv">download the churches (CSV)</a>. This map needs JavaScript.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Dublin Churches and <em>Dublin Data</em> <span class="pv">Version 1.0</span></h1>',f'<h1 class="title">Auckland Churches and <em>Auckland Data</em> <span class="pv">Version {VER}</span></h1>')
body=re.sub(r'a sourced directory with stated gaps · \d+ December 2026','a sourced directory with stated gaps · '+DATE,body)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> from denomination lists or the Charities Register and <span id="ns"></span> from map data only (OpenStreetMap, Overture Maps). Some churches are still missing, above all newer, Pacific, Asian and migrant churches that meet in school halls, community centres and business units. Few dots in an area means "not collected", not "no church".</div>')
body=rep(body,'<option value="d">Denomination\u2019s church list</option><option value="s">OpenStreetMap only</option>','<option value="d">Church list or Charities Register</option><option value="s">Map data only</option>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At the listed address</option><option value="area">Middle of its statistical area (address not shown)</option></select>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and local area, and the evidence for it (a church list or the Charities Register, or map data only). There is no ranking: attendance is not published.</span>')
body=rep(body,'<label class="lbl" for="wm">Colour the 322 electoral divisions by</label>',f'<label class="lbl" for="wm">Colour the {NALL} statistical areas by</label>')
body=rep(body,'<option value="nta">322 electoral divisions (Census 2022)</option><option value="bor">4 local authority areas (residents-weighted)</option>',f'<option value="nta">{NALL} statistical areas (SA2, 2023 Census)</option><option value="bor">{NB} local board areas (residents-weighted)</option>')
body=rep(body,'<label class="chk"><input type="checkbox" id="xsub"> DART, rail and Luas lines</label>','<label class="chk"><input type="checkbox" id="xsub"> Train lines and ferry routes</label>')
x=body.index('<div class="fld"><label class="lbl" for="xst">');y=body.index('</div>',x)+6
body=body[:x]+'<div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">Train stations and ferry terminals</option><option value="ada">Train stations only</option></select></div>'+body[y:]
x=body.index('<div class="fld"><label class="lbl" for="xsc">');y=body.index('</div>',body.index('</select>',x))+6
body=body[:x]+'<div class="fld"><label class="lbl" for="xsc">Schools</label><select id="xsc"><option value="">Hide schools</option><option value="c">All</option><option value="k">Catholic special character</option><option value="e">Anglican special character</option><option value="o">Other Christian special character</option><option value="y">Theological colleges</option></select></div>'+body[y:]
x=body.index('<div class="hint">Point at a station or school');y=body.index('</div>',x)+6
body=body[:x]+'<div class="hint">Point at a station or school for its name. Sources: OpenStreetMap train lines, ferry routes, stations, terminals and schools. Schools are shown when OpenStreetMap tags their religion or their name shows a church character, so some state-integrated schools are missing.</div>'+body[y:]
body=generic(body)
bad=[m.start() for m in re.finditer('Dublin|Ireland|Irish|DART|Luas|ethos|CSO|Eircode',body)]
assert not bad,[body[x-80:x+40] for x in bad]
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
C='2023 Census (Stats NZ, totals by topic for SA2)'
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Four parts, each ranked 0–100 across the NGAP statistical areas with 1,000 or more residents, then averaged: share not Christian (2023 Census), need (NZDep2023 deprivation score), residents per church within a 15-minute walk, and population growth 2018–2023. Higher = a larger gap. Tap an area for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from where people live. Above 20,000 means few residents can reach any church on this map','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on the OpenStreetMap path network from residential buildings, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the statistical area, 2023 Census residents. The list is incomplete: read it with the walk measures','Churches and access'],
 chr:['Christian, %','%','CC, religious affiliation: share of people who stated one (object to answering left out)','Religion (2023 Census)'],
 norel:['No religion, %','%','CC','Religion (2023 Census)'],isl:['Islam, %','%','CC','Religion (2023 Census)'],hin:['Hinduism, %','%','CC','Religion (2023 Census)'],bud:['Buddhism, %','%','CC','Religion (2023 Census)'],
 mrel:['Māori religions, beliefs and philosophies (including Rātana and Ringatū), %','%','CC','Religion (2023 Census)'],objrel:['Objected to answering the religion question, %','%','CC, share of all residents','Religion (2023 Census)'],
 pop:['Residents (2023 Census)','','CC, census usually resident population','People'],
 u15:['Aged under 15','%','CC','People'],o65:['Aged 65 or over','%','CC','People'],
 eur:['European, %','%','CC, ethnic group (people can give more than one, so groups add to more than 100%)','Ethnicity and birthplace'],mao:['Māori, %','%','CC, ethnic group','Ethnicity and birthplace'],pac:['Pacific peoples, %','%','CC, ethnic group','Ethnicity and birthplace'],asn:['Asian, %','%','CC, ethnic group','Ethnicity and birthplace'],melaa:['Middle Eastern, Latin American or African, %','%','CC, ethnic group','Ethnicity and birthplace'],
 bornab:['Born overseas','%','CC, birthplace stated','Ethnicity and birthplace'],bpac:['Born in the Pacific Islands','%','CC','Ethnicity and birthplace'],basia:['Born in Asia','%','CC','Ethnicity and birthplace'],buk:['Born in the UK or Ireland','%','CC','Ethnicity and birthplace'],
 lsam:['Speak Samoan, per 100 residents','%','CC, languages spoken','Languages'],lmao:['Speak te reo Māori, per 100 residents','%','CC, languages spoken','Languages'],loth:['Speak a language other than English, Māori, Samoan or NZ Sign Language, per 100 residents','%','CC, languages spoken','Languages'],lnoeng:['Speak no English or Māori (other languages only), %','%','CC, official language indicator','Languages'],
 dep:['NZDep2023 deprivation score (higher = more deprived)','','NZDep2023 (University of Otago), SA1 scores averaged over the statistical area weighted by residents. About 1,000 is the national average','Need'],
 dec:['NZDep2023 decile (1 least, 10 most deprived), residents-weighted mean','','NZDep2023 (University of Otago), SA1 deciles averaged by residents','Need'],
 crowd:['Households that are crowded (need one or more bedrooms), %','%','CC, household crowding index (Canadian National Occupancy Standard)','Need'],
 soc:['Social housing (Kāinga Ora, council or community housing provider), % of households','%','CC, sector of landlord','Need'],
 nocar:['Households with no motor vehicle, %','%','CC','Need'],
 rentp:['Households renting, %','%','CC, tenure','Housing and growth'],own:['Households owning their home (or in a family trust), %','%','CC, tenure','Housing and growth'],
 rent:['Median weekly rent ($)','','CC, renting households','Housing and growth'],joined:['Joined dwellings (townhouses, flats and apartments), % of private dwellings','%','CC, dwelling type','Housing and growth'],
 grow:['Population change 2018–2023','%','2018 and 2023 Census usually resident population on the same 2023 SA2 boundaries','Housing and growth']};
""".replace('NGAP',str(NG)).replace("'CC'","'"+C+"'").replace("'CC,","'"+C+",")
a=a[:x]+MEAS+a[y:]
a=cut(a,'const PCT=new Set([','])',"const PCT=new Set(['beyond','chr','norel','isl','hin','bud','mrel','objrel','u15','o65','eur','mao','pac','asn','melaa','bornab','bpac','basia','buk','lsam','lmao','loth','lnoeng','crowd','soc','nocar','rentp','own','joined'])")
a=rep(a,"k=='grow'?(v>0?'+':'')+v.toFixed(1)+'%':","k=='grow'?(v>0?'+':'')+v.toFixed(1)+'%':k=='rent'?'$'+Math.round(v):k=='dep'?Math.round(v).toLocaleString():")
a=rep(a,"const SGB=[[53.25,-6.45],[53.47,-6.06]];","const SGB=[[-37.08,174.55],[-36.68,175.0]];")
a=rep(a,"maxBounds:[[52.9,-7.0],[53.9,-5.6]]","maxBounds:[[-37.6,173.9],[-35.6,175.9]]")
a=re.sub(r"map\.attributionControl\.addAttribution\('Data: Central Statistics Office[^']*'\)","map.attributionControl.addAttribution('Data: Stats NZ 2023 Census and boundaries (CC BY 4.0), NZDep2023 (University of Otago), Charities Register (Charities Services), church lists of the denominations named on each card, Overture Maps (CDLA Permissive 2.0), © OpenStreetMap contributors (ODbL)')",a,count=1)
assert 'Stats NZ 2023 Census and boundaries' in a
a=cut(a,"const PLACED={","};","const PLACED={building:'at the church building, as mapped on OpenStreetMap or Overture Maps.',address:'at the point given in the denomination\u2019s own list.',area:'at the middle of its statistical area, because the address on the Charities Register may be a home or an office and is not shown.',none:'not placed on the map: the address could not be found.'};")
a=rep(a,"const SCG=['Catholic ethos','Church of Ireland ethos','Other Christian ethos','Theological college']","const SCG=['Catholic special character','Anglican special character','Other Christian special character','Theological college']")
a=rep(a,"<br>Ethos as tagged on OpenStreetMap'","<br>Special character as tagged on OpenStreetMap or shown by its name'")
a=rep(a,"g.fillText('Dublin Churches and Dublin Data',x0+10,y0+20)","g.fillText('Auckland Churches and Auckland Data',x0+10,y0+20)")
a=rep(a,"'churchmaps.org/dublin · data '","'churchmaps.org/auckland · data '")
a=rep(a,"a.download='dublin_church_map.png'","a.download='auckland_church_map.png'")
a=rep(a,"(ks||['chr','unemp','soc','beyond','ppc'])","(ks||['chr','dep','crowd','beyond','ppc'])")
# church card evidence
a=rep(a,"(c.ti=='d'?'listed by its denomination (see above)'+(c.ev?', also mapped on OpenStreetMap':', not mapped on OpenStreetMap')+'; not checked on the street'","(c.ti=='d'?'listed (see above)'+(c.ev?', also mapped on '+c.ev:', not found on OpenStreetMap or Overture Maps')+(c.ch?'; Charities Register '+c.ch+(c.lg?' (registered name: '+esc(c.lg)+')':''):'')+'; not checked on the street'")
x=a.index(":'not found in the denomination lists u");y=a.index("')",x+5)
old=a[x:y+2];print('EVIDENCE-OLD',old[:300])
a=a[:x]+":'not found in the church lists or the Charities Register under this name. Shown because '+(c.ev||'map data')+' maps it as a church. It may be registered under another name, or it may have moved or closed')"+a[y+2:]
a=rep(a,"encodeURIComponent('Dublin')","encodeURIComponent('Auckland')")
a=cut(a,"'<div class=\"ednote\">Attendance is not published","</div>';","'<div class=\"ednote\">Attendance is not published and this map does not estimate it. Charity annual returns are public but are not joined to churches here, so size is not shown.</div>';")
a=rep(a,"<div class=\"tag\">Electoral division · '+esc(n.b)+(n.r?' · '+esc(n.r)+' area':'')+'</div>","<div class=\"tag\">Statistical area (SA2) · '+esc(n.b)+' local board</div>")
a=rep(a,"<dt>Residents, Census 2022</dt>","<dt>Residents, 2023 Census</dt>")
a=rep(a,"ntaRows(n,['chr','cath','othr','norel','u15','o65','bornab','noncit','blk','asn','flang','unemp','soc','low','noterl','flat','prent','new16','grow'])","ntaRows(n,['chr','norel','u15','o65','eur','mao','pac','asn','bornab','lsam','loth','dep','crowd','soc','nocar','rentp','joined','grow'])")
a=rep(a,"+' from church lists, '+","+' listed, '+")
a=rep(a,"+' OpenStreetMap only)</h3>'","+' map data only)</h3>'") if "+' OpenStreetMap only)</h3>'" in a else a
a=cut(a,"'<div class=\"ednote\">All figures are from Census 2022","</div>'","'<div class=\"ednote\">All figures are from the 2023 Census totals by topic for this statistical area (Stats NZ), apart from NZDep2023 (University of Otago).</div>'")
a=rep(a,"k=='ti'?(c.ti=='d'?'church list':'OpenStreetMap only'):c[k]||''","k=='ti'?(c.ti=='d'?'listed':'map data only'):c[k]||''")
a=rep(a,"(c.ti=='d'?'church list':'OpenStreetMap')","(c.ti=='d'?'listed':'map data')")
a=rep(a,"const h=['name','family','listed_in','tradition','address','eircode','local_authority','electoral_division','languages','placed','evidence','website','latitude','longitude'];","const h=['name','family','listed_in','tradition','address','postcode','local_board','statistical_area','languages','placed','evidence','website','latitude','longitude'];")
a=rep(a,"c.p,c.ti=='d'?'church list':'OpenStreetMap only',c.w,c.la,c.lo]","c.p,c.ti=='d'?'listed':'map data only',c.w,c.la,c.lo]")
a=rep(a,"a.download='dublin_churches.csv'","a.download='auckland_churches.csv'")
a=rep(a,"$('#xst').options[1].textContent='All '+LY.st.length+' stations';$('#xst').options[2].textContent='Rail and DART stations only ('+LY.st.filter(s=>s[4]).length+')';","$('#xst').options[1].textContent='All '+LY.st.length+' stations and ferry terminals';$('#xst').options[2].textContent='Train stations only ('+LY.st.filter(s=>s[4]).length+')';")
a=rep(a,"o[2].textContent='Catholic ethos ('+c(0)+')';o[3].textContent='Church of Ireland ethos ('+c(1)+')';o[4].textContent='Other Christian ethos ('+c(2)+')'","o[2].textContent='Catholic special character ('+c(0)+')';o[3].textContent='Anglican special character ('+c(1)+')';o[4].textContent='Other Christian special character ('+c(2)+')'")
# findings + about
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+'@@TEXT@@'+a[z:]
a=generic(a)
a=a.replace('@@TEXT@@',open('/mnt/project-files/auckland-church-map/build/ak_text.js').read())
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r'Dublin|Irish|DART|Luas|ethos|CSO|F5051|Tailte|Eircode|eircode|2016|Fingal|Church of Ireland',a)]
for l in left: print('LEFT',l)
assert not left
desc=f"Free map of {N:,} churches in the Auckland Region, for churches, denominations, mission groups and researchers planning where to serve. Churches from church lists, the Charities Register, OpenStreetMap and Overture Maps across {NALL} statistical areas, with 2023 Census religion, ethnicity, languages, crowding, social housing, NZDep2023, growth since 2018, walking access and a Church Presence Gap Index."
short=f"Free map of {N:,} churches in the Auckland Region, for churches, denominations, mission groups and researchers planning where to serve."
title=f"Auckland church map: {N:,} churches by neighbourhood | ChurchMaps"
head=src[:src.index('<style')]
m=re.search(r'<script type="application/ld\+json">(.*?)</script>',head,re.S);ld=json.loads(m.group(1))
ldS=json.dumps(ld,ensure_ascii=False)
ldS=ldS.replace('https://churchmaps.org/dublin/','https://churchmaps.org/auckland/').replace('dublin_','auckland_').replace('previews/dublin.png','previews/auckland.png')
ld=json.loads(ldS)
for g in ld['@graph']:
    if g.get('@type')=='WebPage': g['name']=f"Map of {N:,} Auckland churches, by neighbourhood";g['dateModified']=ISO
    if g.get('@type')=='Dataset':
        g['name']='Auckland Churches and Auckland Data';g['description']=desc;g['version']=VER;g['dateModified']=ISO
        for kk in list(g):
            if kk in('spatialCoverage',): g[kk]={"@type":"Place","name":"Auckland Region, New Zealand","geo":{"@type":"GeoShape","box":"-37.3 174.15 -35.9 175.55"}}
        if 'keywords' in g: g['keywords']=['churches','Auckland','New Zealand','church planting','2023 Census','NZDep2023','Church Presence Gap Index']
        if 'creator' in g: pass
        if 'temporalCoverage' in g: g['temporalCoverage']='2018/2026'
ldS=json.dumps(ld,ensure_ascii=False)
for w_ in ['Dublin','Ireland','Irish','Census 2022','CSO']:
    if w_ in ldS: print('LD has',w_,ldS[max(0,ldS.index(w_)-200):ldS.index(w_)+100])
ldS=ldS.replace('Central Statistics Office','Stats NZ')
head=re.sub(r'<script type="application/ld\+json">.*?</script>',lambda _:'<script type="application/ld+json">'+ldS+'</script>',head,flags=re.S)
head=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+short+'">',head)
head=head.replace('https://churchmaps.org/dublin/','https://churchmaps.org/auckland/').replace('https://churchmaps.org/previews/dublin.png','https://churchmaps.org/previews/auckland.png').replace('content="en_IE"','content="en_NZ"')
head=re.sub(r'<title>[^<]*</title>','<title>'+title+'</title>',head)
head=re.sub(r'<meta property="og:title" content="[^"]*">',f'<meta property="og:title" content="Map of {N:,} Auckland churches, by neighbourhood">',head)
head=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+desc+'">',head)
head=re.sub(r'<meta name="twitter:title" content="[^"]*">',f'<meta name="twitter:title" content="Map of {N:,} Auckland churches, by neighbourhood">',head)
head=re.sub(r'<meta name="twitter:description" content="[^"]*">','<meta name="twitter:description" content="'+short+'">',head)
bad=[head[max(0,m.start()-100):m.start()+60] for m in re.finditer('ublin|Ireland|Irish',head)]
assert not bad,bad
tail=src[k:].replace('data-map="Dublin"','data-map="Auckland"')
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n'+tail
assert 'ublin' not in tail
os.makedirs(R+'auckland/data',exist_ok=True)
open(R+'auckland/index.html','w').write(page)
print('written',len(page),'churches',N,'rate %.2f'%RATE,'pop',POP)
PL={'building':'church building (OpenStreetMap or Overture Maps)','address':'point in the denomination list','area':'statistical area centre (address withheld)','none':'not placed'}
with open(R+'auckland/data/auckland_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','registered_name','family','denomination_or_network','network_source','listed_in','charity_number','address','postcode','local_board','statistical_area_sa2','languages_in_name','placed','evidence','mapped_on','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c.get('lg',''),c['fm'],c.get('nw',''),c.get('nws',''),c['dn'],c.get('ch',''),c['a'],c['z'],c['b'],c['nt'],'; '.join(c['lt']),PL[c['p']],'listed' if c['ti']=='d' else 'map data only',c['ev'],c['w'],c['la'] if c['la'] is not None else '',c['lo'] if c['lo'] is not None else ''])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'local_board':c['b'],'statistical_area':c['nt'],'placed':PL[c['p']],'evidence':'listed' if c['ti']=='d' else 'map data only','website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong'] if c['la'] is not None]}
json.dump(gj,open(R+'auckland/data/auckland_churches.geojson','w'),ensure_ascii=False)
K=['pop','p18','grow','chr','norel','isl','hin','bud','mrel','objrel','u15','o65','eur','mao','pac','asn','melaa','bornab','bpac','basia','buk','lsam','lmao','loth','lnoeng','dep','dec','crowd','soc','nocar','rentp','own','rent','joined','ch','ppc','beyond','gap']
with open(R+'auckland/data/auckland_statistical_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['sa2_code','statistical_area','local_board']+K+['gap_rank','gap_rank_p5','gap_rank_p95','part_not_christian','part_need','part_residents_per_church','part_growth','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b']]+[(m[k][0] if k in m and m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*7)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
