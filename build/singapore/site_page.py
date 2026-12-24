import json,sys,re
R='/home/user/freddylaw17.github.io/'
nyc=open(R+'nyc/index.html').read()
body=open('/tmp/sg/nyc_body.html').read()
D=json.load(open('/tmp/sg/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=sum(1 for c in D['cong'] if c['ti']=='s');NN=sum(1 for c in D['cong'] if c['ti']=='n');NSZ=sum(1 for f in D['nta']['features'] if f['properties']['res'])
def rep(old,new,cnt=1):
    global body
    n=body.count(old)
    if n!=cnt: sys.exit('body match %d: %s'%(n,old[:80]))
    body=body.replace(old,new)
i=body.index('<noscript>');j=body.index('</noscript>')+11
body=body[:i]+f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Singapore Churches and Singapore Data</h1><p>A free, open map of {N} churches with a public source across Singapore's 55 planning areas and {NSZ} residential subzones: {ND} from the Commissioner of Charities register, {NN} from the NCCS church directory and {NS} from OpenStreetMap only. Subzone colours show residents, estimated religion, housing, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/hk/">Hong Kong church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>'''+body[j:]
body=re.sub(r'<h1 class="title">New York Churches and <em>New York Data</em>\s*<span class="pv">Version 1.4</span>','<h1 class="title">Singapore Churches and <em>Singapore Data</em> <span class="pv">Version 1.1</span>',body)
assert 'Singapore Churches and <em>' in body
rep('a sourced directory with stated gaps · 16 December 2026','a sourced directory with stated gaps · 22 December 2026')
i=body.index('<div class="notice" role="note">');j=body.index('</div>',i)+6
body=body[:i]+'<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> from the Commissioner of Charities register, <span id="nn"></span> from the NCCS church directory and <span id="ns"></span> from OpenStreetMap only. Many churches meet in rented halls, schools and offices under another name. Few dots in an area means "not collected", not "no church". Religion figures for subzones are estimates.</div>'+body[j:]
rep('<option value="d">Official directory</option><option value="s">Two independent records</option>','<option value="d">Charity register</option><option value="n">NCCS directory</option><option value="s">OpenStreetMap only</option>')
rep('<label class="lbl" for="fb">Borough</label>','<label class="lbl" for="fb">Planning area</label>')
i=body.index('<select id="fp">');j=body.index('</select>',i)+9
body=body[:i]+'<select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At the address</option><option value="postcode">At the postcode</option><option value="street">On its street (approximate)</option><option value="area">Subzone centre (home address)</option><option value="none">Not placed</option></select>'+body[j:]
rep('<option value="b">Sort: borough</option><option value="nt">Sort: neighbourhood</option>','<option value="b">Sort: planning area</option><option value="nt">Sort: subzone</option>')
i=body.index('<span class="listkey">');j=body.index('</span>',i)+7
body=body[:i]+'<span class="listkey">On each row: the church, its family and subzone, and the evidence for it (the charity register, or OpenStreetMap only). There is no ranking: church accounts are not open to read and attendance is not published.</span>'+body[j:]
rep('<h2>New York data: colour the neighbourhoods</h2>','<h2>Singapore data: colour the subzones</h2>')
rep('<label class="lbl" for="wm">Colour the 197 residential neighbourhoods by</label>',f'<label class="lbl" for="wm">Colour the {NSZ} residential subzones by</label>')
rep('<div class="hint">Outlines the neighbourhoods in the highest quarter on both measures, and shows how closely the two go together.</div>','<div class="hint">Outlines the subzones in the highest quarter on both measures, and shows how closely the two go together.</div>')
rep('<option value="nta">262 neighbourhoods (NTAs)</option><option value="bor">5 boroughs (residents-weighted)</option>','<option value="nta">332 subzones</option><option value="bor">55 planning areas (residents-weighted)</option>')
i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
body=body[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> subzones that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a subzone to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map: four parts with equal weight (not Christian, need, residents per church within a 15-minute walk, growth). Other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+body[j:]
i=body.index('<div class="pane" id="pane-x" hidden>');j=body.index('</aside>',i)
body=body[:i]+'''<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">
      <h2>Map layers</h2>
      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Subzone colours turn half see-through.</div></div>
      <label class="chk"><input type="checkbox" id="xbor" checked> Planning area outlines</label>
      <label class="chk"><input type="checkbox" id="xlab" checked> Planning area names (when zoomed in)</label>
      <label class="chk"><input type="checkbox" id="xnp"> Fade subzones with few or no residents</label>
      <h2 style="margin-top:16px">Transport</h2>
      <label class="chk"><input type="checkbox" id="xsub"> MRT and LRT lines</label>
      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All stations</option><option value="ada">MRT stations only</option></select></div>
      <h2 style="margin-top:16px">Housing</h2>
      <div class="fld"><label class="lbl" for="xnh">New HDB blocks</label><select id="xnh"><option value="">Hide new HDB blocks</option><option value="b">HDB blocks under construction</option></select></div>
      <h2 style="margin-top:16px">Christian schools and seminaries</h2>
      <div class="fld"><label class="lbl" for="xsc">Schools</label><select id="xsc"><option value="">Hide schools</option><option value="c">All</option><option value="k">Catholic schools</option><option value="m">Methodist schools</option><option value="e">Anglican schools</option><option value="p">Presbyterian schools</option><option value="y">Seminaries and Bible colleges</option></select></div>
      <div class="hint">Point at a station, block or school for its name. New HDB blocks: point at one for the number of churches on this map within 500 m. Sources: Land Transport Authority station exits; OpenStreetMap rail lines; Housing &amp; Development Board building outlines; Ministry of Education school directory (affiliation read from the school's name); Commissioner of Charities register for seminaries and Bible colleges. Migrant worker dormitories are not shown: their residents are outside the population figures.</div>
    </div></div>
  '''+body[j:]
rep('aria-label="Map of New York City neighbourhoods and churches"','aria-label="Map of Singapore subzones and churches"')
rep('aria-label="Details of the selected church or neighbourhood"','aria-label="Details of the selected church or subzone"')
assert 'New York' not in body and 'neighbourhood' not in body.lower(), [m.start() for m in re.finditer('New York|eighbourhood',body)]
app=open('/tmp/sg/site/app.js').read().replace('/* ---------- borough figures (residents-weighted mean of neighbourhood values) */','/* ---------- planning-area figures (residents-weighted mean of subzone values) */')
for bad in ['New York','NYCHA','borough','Borough','neighbourhood']:
    for m in re.finditer(bad,app): print('app still has',bad,app[max(0,m.start()-60):m.start()+40].replace('\n',' '))
# head
i=nyc.index('<style');k=nyc.index('<body')
style=nyc[i:k]
desc=f"Free map of {N} churches in Singapore, for churches, mission groups and researchers planning where to serve. Covers churches with a public source across 55 planning areas and {NSZ} subzones, with residents, estimated religion, housing, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/singapore/","url":"https://churchmaps.org/singapore/","name":f"Map of {N} Singapore churches, by planning area and subzone","inLanguage":"en","dateModified":"2026-12-22","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/singapore/#dataset","name":"Singapore Churches and Singapore Data","url":"https://churchmaps.org/singapore/","description":desc,"version":"1.1","dateModified":"2026-12-22","datePublished":"2026-12-22","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Singapore"},"temporalCoverage":"2020/2026"}]}
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="https://churchmaps.org/singapore/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Singapore church map: {N} churches by planning area and subzone | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N} Singapore churches, by planning area and subzone">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://churchmaps.org/singapore/"><meta property="og:image" content="https://churchmaps.org/previews/singapore.png"><meta property="og:locale" content="en_SG">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld)}</script>
'''
li=nyc.index('<script>/* @preserve');lj=nyc.index('</script>',li)+9
leaflet=nyc[li:lj]
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+app+'\n</script>\n<script src="../vendor/track.js" data-map="Singapore"></script>\n</body>\n</html>\n'
import os
os.makedirs(R+'singapore',exist_ok=True)
open(R+'singapore/index.html','w').write(page)
print('written',len(page))

# downloads
import csv,io
os.makedirs(R+'singapore/data',exist_ok=True)
import shutil;shutil.copy('/tmp/sg/denom_evidence.csv',R+'singapore/data/singapore_denomination_evidence.csv')
with open(R+'singapore/data/singapore_denomination_evidence.csv','a',newline='') as f:
    w=csv.writer(f)
    for c in sorted(D['cong'],key=lambda c:c['n']):
        if c['ti']=='n': w.writerow([c['id'],c['n'],'(added: not on the map before)',c['fm'],c['dm'],'NCCS member list','https://nccs.org.sg/about/members/full-founder-members/ ; address: https://directory.streamsoflife.sg/','NCCS member congregation; address from the NCCS online church directory'])
FN={f[0]:f[1] for f in D['fam']}
PL={'building':'church building (OpenStreetMap)','address':'street address','postcode':'postcode','street':'street (approximate)','postcode area':'postcode area (approximate)','area':'subzone centre (home address withheld)','none':'not placed'}
with open(R+'singapore/data/singapore_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','register','address','postcode','planning_area','subzone','languages_in_name','placed','evidence','website','latitude','longitude','denomination_or_network','denomination_source'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c['fm'],c['dn'],c['a'],c['z'],c['b'],c['nt'],'; '.join(c['lt']),PL[c['p']],{'d':'charity register','n':'NCCS directory'}.get(c['ti'],'OpenStreetMap only'),c['w'],c['la'] if c['la'] is not None else '',c['lo'] if c['lo'] is not None else '',c.get('dm',''),c.get('ds','')])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'denomination_or_network':c.get('dm',''),'planning_area':c['b'],'subzone':c['nt'],'placed':PL[c['p']],'evidence':{'d':'charity register','n':'NCCS directory'}.get(c['ti'],'OpenStreetMap only'),'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong'] if c['la'] is not None]}
json.dump(gj,open(R+'singapore/data/singapore_churches.geojson','w'),ensure_ascii=False)
K=['pop','chg','chr','cath','norel','chrpa','bud','isl','hin','u15','o65','chi','mal','ind','oth','hdb','hdb12','condo','landed','inc','noemp','uni','en','zh','dia','ms','ta','uc','ch','ppc','beyond','gap']
with open(R+'singapore/data/singapore_subzones.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['subzone_code','subzone','planning_area','region']+K+['gap_rank','gap_rank_p5','gap_rank_p95','part_not_christian','part_need','part_residents_per_church','part_growth','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['r']]+[(m[k][0] if k in m and m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*7)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
