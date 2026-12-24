# church card
x=a.index("'<dl><dt>Register</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Register</dt><dd>'+esc(c.dn||'not found on the CRA charity register under this name')+'</dd>'+(c.rev?'<dt>Revenue, '+c.ry+' return</dt><dd>C$'+c.rev.toLocaleString()+' <small>(total revenue on the charity\u2019s T3010 return to the Canada Revenue Agency)</small></dd>':'')+(c.nw?'<dt>Denomination or network</dt><dd>'+esc(c.nw)+' <small>('+({name:'from its name',gifts:'from its gifts to that body, in its T3010 return',website:'from its own website',directory:'listed in that body\u2019s own church finder'}[c.nws]||'')+')</small></dd>':'')+'<dt>Tradition</dt><dd>'+esc(c.t)+' (from the name and register)</dd><dt>Address</dt><dd>'+esc(c.a||(c.p=='area'?'not shown: the registered address may be a home':'not given in the records'))+'</dd><dt>Area</dt><dd>'+(c.nt?esc(c.nt)+', '+esc(c.b):'not placed')+'</dd>'+(c.L.length?'<dt>Language or community</dt><dd>'+esc(c.L.join(', '))+'<br><small>'+esc(c.lb)+'. A name shows which community a church names itself for, not the language of every service.</small></dd>':'')+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='d'?'a registered charity on the Canada Revenue Agency list of charities (Christianity)'+(c.ev?', also mapped on OpenStreetMap':', not mapped on OpenStreetMap')+'; not checked on the street':'not found on the CRA charity register under this name. Shown because OpenStreetMap maps it as a Christian place of worship. It may be registered under another name, or it may have moved or closed')+'</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"encodeURIComponent('Singapore 新加坡')","encodeURIComponent('Toronto')")
a=rep(a,"'<h3>Its subzone: '","'<h3>Its neighbourhood: '")
a=cut(a,"'<div class=\"ednote\">Attendance and finances are not shown.","</div>';","'<div class=\"ednote\">Attendance is not published and this map does not estimate it. Revenue comes from the charity\\u2019s latest T3010 return in the CRA open data (2024 or 2025). One charity can run several congregations, so revenue is only a rough sign of size.</div>';")
a=rep(a,"' in the middle Singapore subzone'","' in the middle Toronto neighbourhood'")
a=rep(a,"<div class=\"tag\">Subzone · '+esc(n.b)+' planning area</div>","<div class=\"tag\">Neighbourhood · '+esc(n.b)+(n.r?' · '+esc(n.r):'')+'</div>")
a=rep(a,"ntaRows(n,['chg','chr','cath','norel','chi','mal','ind','u15','o65','hdb','hdb12','condo','landed','inc','uc'])","ntaRows(n,['chr','cath','ang','unit','orth','prot','cnos','norel','isl','hin','u15','o65','imm','vm','olang','lim','soc','inc','hi','rent','pipe'])")
a=rep(a,"'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this subzone</button></div>'","'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this neighbourhood</button></div>'")
a=rep(a,"+' on the charity register, '+","+' on the CRA register, '+")
a=rep(a,"'<p class=\"hint\">Nothing collected here yet. That does not mean there is no church: many churches meet in rented halls, schools and offices.</p>')+","'<p class=\"hint\">Nothing collected here yet. That does not mean there is no church: many churches meet in schools, plazas and offices.</p>')+")
a=cut(a,"'<div class=\"ednote\">Religion figures for a subzone are estimates","</div>'","'<div class=\"ednote\">Religion, language, housing and income figures are from the 2021 Census neighbourhood profiles (City of Toronto, 25% sample); planned homes are from the City Planning Development Pipeline.</div>'")
a=rep(a,"'<p>Few or no residents (fewer than 100 in June 2025): industrial, business, nature or military land.</p>'","'<p>Fewer than 1,000 residents. Not ranked.</p>'")
a=rep(a,"'<p class=\"hint\">Not ranked: fewer than 1,000 residents.</p>'","'<p class=\"hint\">Not ranked.</p>'")
a=rep(a,"const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Planning area'],['nt','Subzone'],['a','Address'],['ti','Evidence'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Former city'],['nt','Neighbourhood'],['a','Address'],['ti','Evidence'],['p','Placed']];")
a=rep(a,"k=='ti'?(c.ti=='d'?'charity register':'OpenStreetMap only'):c[k]||''","k=='ti'?(c.ti=='d'?'CRA register':'OpenStreetMap only'):c[k]||''")
a=rep(a,"const h=['name','family','register','tradition','address','postcode','planning_area','subzone','languages','placed','evidence','website','latitude','longitude'];","const h=['name','family','register','tradition','address','postal_code','former_city','neighbourhood','languages','revenue_cad','placed','evidence','website','latitude','longitude'];")
a=rep(a,"[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'charity register':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.rev||'',c.p,c.ti=='d'?'CRA register':'OpenStreetMap only',c.w,c.la,c.lo]")
a=rep(a,"a.download='singapore_churches.csv'","a.download='toronto_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='MRT stations only ('+LY.st.filter(s=>s[4]).length+')';","$('#xst').options[2].textContent='Subway stations only ('+LY.st.filter(s=>s[4]).length+')';")
a=rep(a,"$('#xnh').options[1].textContent='HDB blocks under construction ('+LY.hs.length.toLocaleString()+')';","")
a=cut(a,"{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;","}$('#ncc')","{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;o[1].textContent='All '+LY.sch.length+' schools and colleges';o[2].textContent='Catholic board schools ('+c(0)+')';o[3].textContent='Catholic independent schools ('+c(1)+')';o[4].textContent='Other Christian independent schools ('+c(2)+')';o[5].textContent='Theological colleges ('+c(3)+')'}$('#ncc')")
a=rep(a,"const k=['c','k','m','e','p','y'].find(x=>ly.includes(x));","const k=['c','k','e','o','y'].find(x=>ly.includes(x));")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Singapore churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Toronto churches with a source'")
a=rep(a,".bindTooltip('<b>HDB '+esc(s[2])+'</b><br>Under construction<br>'",".bindTooltip('<b>'+esc(s[2])+'</b><br>'")
a=rep(a,"($('#xnh').value?'<span><i style=\"background:#e8890c\"></i>HDB block under construction</span>':'')","''")
a=rep(a,"<dt>Residents, June 2025</dt>","<dt>Residents, 2021 Census</dt>")
# findings + about
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/tor/build/site_text.js').read()+a[z:]
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer('Singapore|ubzone|lanning area|HDB|MRT|S\\$|Sydney|ACNC|SEIFA|suburb',a)]
for l in left: print('LEFT',l)
assert not left
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/toronto/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Toronto church map: {N:,} churches by neighbourhood | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N:,} Toronto churches, by neighbourhood">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/toronto/"><meta property="og:image" content="https://churchmaps.org/previews/toronto.png"><meta property="og:locale" content="en_CA">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
'''
desc=f"Free map of {N:,} churches in the City of Toronto, for churches, denominations, mission groups and researchers planning where to serve. Churches from the Canada Revenue Agency charity list and OpenStreetMap across {NA} neighbourhoods, with 2021 Census religion and languages, low income, planned homes, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/toronto/","url":"https://churchmaps.org/toronto/","name":f"Map of {N:,} Toronto churches, by neighbourhood","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/toronto/#dataset","name":"Toronto Churches and Toronto Data","url":"https://churchmaps.org/toronto/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"City of Toronto, Ontario, Canada"},"temporalCoverage":"2021/2026"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Toronto"></script>\n</body>\n</html>\n'
os.makedirs(R+'toronto/data',exist_ok=True)
open(R+'toronto/index.html','w').write(page)
print('written',len(page))
PL={'building':'church building (OpenStreetMap)','address':'registered street address (City of Toronto address points)','area':'neighbourhood centre (address withheld)','none':'not placed'}
with open(R+'toronto/data/toronto_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','denomination_or_network','network_source','register','address','postal_code','former_city','neighbourhood','languages_in_name','revenue_cad','revenue_return_year','placed','evidence','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c['fm'],c.get('nw',''),c.get('nws',''),c['dn'],c['a'],c['z'],c['b'],c['nt'],'; '.join(c['lt']),c.get('rev',''),c.get('ry',''),PL[c['p']],'CRA register' if c['ti']=='d' else 'OpenStreetMap only',c['w'],c['la'] if c['la'] is not None else '',c['lo'] if c['lo'] is not None else ''])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'former_city':c['b'],'neighbourhood':c['nt'],'placed':PL[c['p']],'evidence':'CRA register' if c['ti']=='d' else 'OpenStreetMap only','website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong'] if c['la'] is not None]}
json.dump(gj,open(R+'toronto/data/toronto_churches.geojson','w'),ensure_ascii=False)
K=['pop','chr','cath','ang','orth','unit','prot','cnos','pent','bap','pres','norel','isl','hin','bud','sik','jud','u15','o65','imm','rec','vm','blk','indg','olang','man','can','tag','tam','pun','per','spa','por','ita','kor','rus','urd','ara','ben','guj','vie','som','gre','pol','ukr','lim','soc','inc','hi','sdet','rent','pipe','built','ch','ppc','beyond','gap']
with open(R+'toronto/data/toronto_neighbourhoods.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['neighbourhood_number','neighbourhood','former_city','tsns_2020']+K+['gap_rank','gap_rank_p5','gap_rank_p95','part_not_christian','part_low_income','part_residents_per_church','part_planned_homes','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['r']]+[(m[k][0] if k in m and m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*7)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
