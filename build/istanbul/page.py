import json,re,os,csv
R='/home/user/freddylaw17.github.io/'
D=json.load(open('/tmp/ist/D.json'))
N=len(D['cong'])
style=open('/tmp/ist/site/style.html').read().replace('</style>\n<!-- Google','.card button.lnk{background:none;border:0;padding:0;color:var(--accent);text-decoration:underline;cursor:pointer;font:inherit;text-align:left}\n</style>\n<!-- Google',1)
leaf=open('/tmp/ist/site/leaflet.html').read()
app=open('/tmp/ist/site/app.js').read()
body=open('/tmp/ist/site/body.html').read().replace('__N__',str(N))
def pick(s,i):
    return re.sub(r'⟦(.*?)‖(.*?)⟧',lambda m:m.group(1+i),s,flags=re.S)
for i,lang in enumerate(['en','tr']):
    fa=open('/tmp/ist/site/fa_%s.js'%lang).read()
    js=pick(app.replace('FINDINGS_ABOUT',fa),i)
    b=pick(body,i)
    assert '⟦' not in js+b and '‖' not in js+b
    url='https://churchmaps.org/istanbul/'+('tr/' if lang=='tr' else '')
    if lang=='en':
        title='Istanbul church map: churches by neighbourhood and district | Church Maps'
        h1='Istanbul Churches and Istanbul Data'
        desc=f"Free map of the {N} churches in Istanbul with a public source (Greek, Armenian, Syriac, Bulgarian and Russian Orthodox, Catholic, Anglican and Protestant), with Istanbul's 963 neighbourhoods coloured by residents, growth and distance to the nearest church. A sourced directory with stated gaps."
        ogl='en_GB'
    else:
        title='İstanbul kilise haritası: mahalle ve ilçelere göre kiliseler | Church Maps'
        h1='İstanbul Kiliseleri ve İstanbul Verileri'
        desc=f"İstanbul’da kamuya açık kaynağı olan {N} kilisenin ücretsiz haritası (Rum, Ermeni, Süryani, Bulgar ve Rus Ortodoks, Katolik, Anglikan ve Protestan); İstanbul’un 963 mahallesi nüfus, büyüme ve en yakın kiliseye uzaklığa göre renklendirildi. Boşlukları belirtilmiş, kaynaklı bir rehber."
        ogl='tr_TR'
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},
     {"@type":"WebPage","@id":url,"url":url,"name":h1,"inLanguage":lang,"dateModified":"2026-12-22","isPartOf":{"@id":"https://churchmaps.org/#site"}},
     {"@type":"Dataset","@id":"https://churchmaps.org/istanbul/#dataset","name":"Istanbul Churches and Istanbul Data","url":"https://churchmaps.org/istanbul/","description":desc,"version":"1.0","dateModified":"2026-12-22","datePublished":"2026-12-22","inLanguage":lang,"isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Istanbul, Türkiye"},"temporalCoverage":"2013/2026"}]}
    head=f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/istanbul/"><link rel="alternate" hreflang="tr" href="https://churchmaps.org/istanbul/tr/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/istanbul/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{title}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="{h1}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://churchmaps.org/previews/istanbul.png"><meta property="og:locale" content="{ogl}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
    tp='../vendor/track.js' if lang=='en' else '../../vendor/track.js'
    page=head+style+b+'\n'+leaf+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+js+'\n</script>\n<script src="'+tp+'" data-map="Istanbul"></script>\n</body>\n</html>\n'
    d=R+'istanbul/'+('tr/' if lang=='tr' else '')
    os.makedirs(d,exist_ok=True);open(d+'index.html','w').write(page);print(lang,len(page))
# downloads
os.makedirs(R+'istanbul/data',exist_ok=True)
TR={'GO':'Greek Orthodox (Ecumenical Patriarchate)','JO':'Greek Orthodox (Patriarchate of Jerusalem)','RO':'Russian Orthodox','BO':'Bulgarian Orthodox','RMO':'Romanian Orthodox','AA':'Armenian Apostolic','SO':'Syriac Orthodox','CO':'Coptic Orthodox','LC':'Latin Catholic','AC':'Armenian Catholic','GC':'Georgian Catholic','AN':'Anglican','HP':'Historic Protestant','AE':'Armenian Evangelical','PR':'Turkish Protestant (TeK member)'}
with open(R+'istanbul/data/istanbul_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','local_name','family','tradition','denomination','district','neighbourhood','placed','website','sources','latitude','longitude'])
    for c in D['cong']: w.writerow([c['id'],c['n'],c.get('tn',''),c['fm'],TR[c['tr']],c['dn'],c['b'],c['nt'],c['p'],c['w'],' '.join(c['src']),c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'local_name':c.get('tn',''),'family':c['fm'],'tradition':TR[c['tr']],'denomination':c['dn'],'placed':c['p'],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong'] if c['la'] is not None]}
json.dump(gj,open(R+'istanbul/data/istanbul_churches.geojson','w'),ensure_ascii=False)
with open(R+'istanbul/data/istanbul_neighbourhoods.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['neighbourhood','district','residents_2013','residents_2017','residents_2022','area_km2','residents_per_km2','change_2013_2022_pct','change_2017_2022_pct','km_nearest_church','walk_km_nearest_church','km_nearest_eastern_orthodox','km_nearest_oriental_orthodox','km_nearest_catholic','km_nearest_protestant_anglican','nearest_church_id','distance_gap','gap_rank','gap_rank_best','gap_rank_worst','robust_top_fifth'])
    for x in D['nta']['features']:
        p=x['properties'];m=p['m'];g=p['gr'] or [None,None,None]
        w.writerow([p['n'],p['b'],p['p13'],p['p17'],m['pop'][0],p['km2'],m['dens'][0],m['chg13'][0],m['chg17'][0],m['line'][0],m['walk'][0],m['lineO'][0],m['lineA'][0],m['lineC'][0],m['lineP'][0],p['nc'],m['gap'][0],g[0],g[1],g[2],'yes' if p['cc']=='l' else ''])
