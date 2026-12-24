# Niamey page from the live Doha page (Dubai/Doha/Algiers template, phone and parity fixes included). Every replacement must match exactly once.
import json,re,os,csv
R='/home/user/freddylaw17.github.io/'
D=json.load(open('/tmp/nia/work/D.json'))
for c in D['cong']:
    if not c['note'].startswith('In French'): c['note']='In French: '+c['fr']+'. '+c['note']
t=open(R+'doha/index.html').read()
N=len(D['cong']);NZ=len(D['nta']['features']);NM=len(D['boro'])
TOT=round(sum(f['properties']['m']['pop'][0] for f in D['nta']['features']))
NCAT=sum(1 for c in D['cong'] if c['g']=='C')
def rep(a,b,n=1):
    global t
    c=t.count(a);assert c==n,(c,a[:120]);t=t.replace(a,b)
def sub(p,b,flags=re.S):
    global t
    t2,c=re.subn(p,b.replace('\\','\\\\'),t,count=1,flags=flags);assert c==1,p[:80];t=t2
def between(a,b,new):
    global t
    i=t.index(a);j=t.index(b,i);t=t[:i]+new+t[j:]
desc=f"Free map of {N} publicly listed churches in Niamey, Catholic and Protestant, with {NZ} quartiers and villages coloured by residents, growth, wealth and road distance to the nearest church. Sourced, with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":"https://churchmaps.org/niamey/","url":"https://churchmaps.org/niamey/","name":"Map of Niamey churches and quartiers","inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":"https://churchmaps.org/niamey/#dataset","name":"Niamey Churches and Niamey Data","url":"https://churchmaps.org/niamey/","description":desc,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Niamey Capital District, Niger"},"temporalCoverage":"2020/2026"}]}
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="https://churchmaps.org/niamey/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Niamey church map: churches and {NZ} quartiers and villages | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of Niamey churches and quartiers">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://churchmaps.org/niamey/"><meta property="og:image" content="https://churchmaps.org/previews/niamey.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
t=head+t[t.index('<style'):]
sub(r'<noscript><div style.*?</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Niamey Churches and Niamey Data</h1><p>A free, open map of {N} publicly listed church buildings in Niamey, the capital of Niger: the {NCAT} Catholic parishes of the city named by the Archdiocese of Niamey, and Protestant and evangelical churches named on OpenStreetMap, among them the Evangelical Church of the Republic of Niger (EERN), Baptist, Assemblies of God and Seventh-day Adventist churches. Each was checked by hand. Colours show {NZ} quartiers and villages of the Niamey Capital District ({TOT:,} residents, WorldPop 2025 estimate) by residents, growth, household wealth and road distance to the nearest church. Private gatherings are never shown.</p><p>The interactive map needs JavaScript. Data: <a href="/niamey/data/niamey_churches.csv">niamey_churches.csv</a> · <a href="/niamey/data/niamey_churches.geojson">niamey_churches.geojson</a> · <a href="/niamey/data/niamey_areas.csv">niamey_areas.csv</a></p><p>Also: <a href="/lagos/">Lagos church map</a> · <a href="/algiers/">Algiers church map</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
rep('Doha Churches and <em>Qatar Data</em>','Niamey Churches and <em>Niamey Data</em>')
sub(r'<div class="notice" role="note">.*?</div>','<div class="notice" role="note"><b>Only publicly listed churches.</b> This map shows <span id="ntot"></span> church buildings in Niamey that a public source lists: the Catholic parishes named by the Archdiocese of Niamey and Protestant and evangelical churches named on open maps<span id="nd" hidden></span><span id="ns" hidden></span>. It is far from every church in the city. Private gatherings are never shown. There are no religion figures for the quartiers.</div>')
rep('<label class="lbl" for="fb">Municipality</label>','<label class="lbl" for="fb">Arrondissement</label>')
rep('<option value="b">Sort: municipality</option><option value="nt">Sort: zone</option>','<option value="b">Sort: arrondissement</option><option value="nt">Sort: area</option>')
rep('<span class="listkey">On each row: the church, its family and site, and whether it is a church building or a congregation meeting in one. There is no ranking: attendance and accounts are not published.</span>','<span class="listkey">On each row: the church, its family and area. There is no ranking: attendance and accounts are not published.</span>')
rep('<h2>Qatar data: colour the zones</h2>','<h2>Niamey data: colour the areas</h2>')
rep('Colour the 83 census zones with residents by',f'Colour the {NZ} quartiers and villages by')
rep('Outlines the zones in the highest quarter','Outlines the areas in the highest quarter')
rep('<option value="nta">91 census zones</option><option value="bor">8 municipalities (residents-weighted)</option>',f'<option value="nta">{NZ} quartiers and villages</option><option value="bor">{NM} arrondissements (residents-weighted)</option>')
rep('zones that stay in the top fifth of the distance gap','areas that stay in the top fifth of the distance gap')
rep('Qatar publishes no zone figures on religion, income or nationality, so the London Church Presence Gap Index cannot be built here; the distance gap takes its place.','Niger publishes no figures on religion for the quartiers of Niamey, so the London Church Presence Gap Index cannot be built here; the distance gap takes its place.')
rep('Point at a zone to see its name. Tap it for its numbers.','Point at an area to see its name. Tap it for its numbers.')
rep('Zone colours turn half see-through.','Area colours turn half see-through.')
rep('<input type="checkbox" id="xbor" checked> Municipality outlines','<input type="checkbox" id="xbor" checked> Arrondissement outlines')
rep('<input type="checkbox" id="xlab" checked> Municipality names (when zoomed in)','<input type="checkbox" id="xlab" checked> Arrondissement names (when zoomed in)')
rep('Fade zones with few or no residents','Fade areas with few or no residents')
rep('<input type="checkbox" id="xsub"> Doha Metro and tram lines','<input type="checkbox" id="xsub"> Main roads')
rep('<div class="fld"><label class="lbl" for="xst">Stations</label>','<div class="fld" style="display:none"><label class="lbl" for="xst">Stations</label>')
sub(r'<div class="hint">Point at a station for its name\. Lines and the 37 Doha Metro stations.*?</div>','<div class="hint">Trunk and primary roads, including the bridges over the Niger: OpenStreetMap. Niamey has no metro or tram.</div>')
rep('aria-label="Map of Qatar census zones and churches"','aria-label="Map of Niamey quartiers and churches"')
rep('aria-label="Details of the selected church or zone"','aria-label="Details of the selected church or area"')
rep('<option value="d">Church building</option><option value="s">Congregation meeting in one</option>','<option value="d">Church building</option>')
rep('<option value="compound">In the complex (approximate)</option>','<option value="area">In its quartier (approximate)</option>')
