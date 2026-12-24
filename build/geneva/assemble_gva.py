import json,sys,os,csv
sys.path.insert(0,'/tmp/gva/build')
from text_gva import FA
R='/home/user/freddylaw17.github.io/';S='/tmp/gva/site/';S2='/tmp/gva/site2/'
D=json.load(open('/tmp/gva/out/D.json'))
N=len(D['cong']);NU=len(D['nta']['features'])
style=open(S+'style.html').read().replace('</style>','@media(max-width:860px){.uxhdr{flex-wrap:wrap;row-gap:6px}}\n</style>',1); leaflet=open(S+'leaflet.html').read()
CFG={'en':dict(url='https://churchmaps.org/geneva/',other='/geneva/fr/',otherl='Version française',dl='data/',dpath='d.js',loc='en_GB',
   title=f'Geneva church map: {N} churches in Grand Genève | Church Maps',
   h=f'Map of {N} churches in Grand Genève, by commune',
   desc=f"Free map of {N} churches in Grand Genève: the canton of Geneva, the district of Nyon and the French Genevois in Ain and Haute-Savoie, for churches, parishes, mission groups and researchers planning where to serve. Churches with a public source (church directories, the French Sirene register, church websites and OpenStreetMap) across {NU} communes and City of Geneva sectors, with residents, need, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."),
 'fr':dict(url='https://churchmaps.org/geneva/fr/',other='/geneva/',otherl='English version',dl='../data/',dpath='../d.js',loc='fr_CH',
   title=f'Carte des églises du Grand Genève : {N} églises | Church Maps',
   h=f'Carte de {N} églises du Grand Genève, par commune',
   desc=f"Carte libre et gratuite de {N} églises du Grand Genève : canton de Genève, district de Nyon et Genevois français (Ain et Haute-Savoie), pour les églises, paroisses, œuvres et chercheurs qui préparent leur action. Églises ayant une source publique (annuaires d’églises, répertoire Sirene, sites des églises et OpenStreetMap) dans {NU} communes et secteurs de la Ville de Genève, avec habitants, besoin, croissance, accès à pied et un indice d’écart de présence d’églises. Un répertoire sourcé aux lacunes déclarées.")}
def head(l):
    c=CFG[l]
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":c['url'],"url":c['url'],"name":c['h'],"inLanguage":l,"dateModified":"2026-12-22","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/geneva/#dataset","name":"Grand Genève Churches and Data" if l=='en' else "Églises et données du Grand Genève","url":c['url'],"description":c['desc'],"version":"1.0","dateModified":"2026-12-22","datePublished":"2026-12-22","inLanguage":l,"isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Grand Genève: canton of Geneva, district of Nyon (Vaud), Pays de Gex, Genevois, Annemasse, Chablais (France)"},"temporalCoverage":"2011/2026"}]}
    return f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{c['desc']}">
<link rel="canonical" href="{c['url']}">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/geneva/"><link rel="alternate" hreflang="fr" href="https://churchmaps.org/geneva/fr/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/geneva/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{c['title']}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="{c['h']}">
<meta property="og:description" content="{c['desc']}">
<meta property="og:url" content="{c['url']}"><meta property="og:image" content="https://churchmaps.org/previews/geneva.png"><meta property="og:locale" content="{c['loc']}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
SW="\n{const a=document.getElementById('langsw');if(a){const u=()=>{a.href=OTHER+location.hash};u();addEventListener('hashchange',u);a.addEventListener('click',u)}}\n"
def page(l):
    c=CFG[l];app=open(S2+f'app_{l}.js').read();body=open(S2+f'body_{l}.html').read()
    assert '/*FINDINGS_ABOUT*/' in app
    app=app.replace('/*FINDINGS_ABOUT*/',FA[l])
    pre=f"const OTHER='{c['other']}',OTHERL='{c['otherl']}',DL='{c['dl']}';\n"
    return head(l)+style+body+'\n'+leaflet+f'\n<script src="{c["dpath"]}"></script>\n<script>\n'+pre+app+SW+'\n</script>\n<script src="/vendor/track.js" data-map="Geneva"></script>\n</body>\n</html>\n'
os.makedirs(R+'geneva/fr',exist_ok=True)
open(R+'geneva/d.js','w').write('const D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n')
open(R+'geneva/index.html','w').write(page('en'))
open(R+'geneva/fr/index.html','w').write(page('fr'))
# downloads
O=R+'geneva/data/';os.makedirs(O,exist_ok=True)
FAM={f[0]:f[1] for f in D['fam']}
PL={'building':'church building (OpenStreetMap)','address':'directory or register address','area':'commune centre (no public address)'}
H=['id','name','family','directory','tradition','address','area_group','commune','commune_or_sector','unit_id','languages','placed','evidence','website','openstreetmap','latitude','longitude']
rows=[[c['id'],c['n'],FAM[c['g']],c['dn'],c['t'],c['a'],c['b'],c['cm'],c['nt'],c['ni'],'; '.join(c['lt']),PL[c['p']],'directory or register' if c['ti']=='d' else 'OpenStreetMap only',c['w'],c['osm'],c['la'],c['lo']] for c in sorted(D['cong'],key=lambda c:c['n'])]
with open(O+'grand_geneve_churches.csv','w',newline='',encoding='utf-8') as f: w=csv.writer(f);w.writerow(H);w.writerows(rows)
json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[r[16],r[15]]},'properties':dict(zip(H[:15],r[:15]))} for r in rows]},open(O+'grand_geneve_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
K=[('pop','residents'),('chg','residents_change_per_year_pct'),('u15','aged_under_15_pct'),('o65','aged_65_plus_pct'),('etr','foreign_nationals_pct_ch'),('sa','social_assistance_rate_pct_ch'),('pov','poverty_rate_pct_fr'),('med','median_income_eur_fr'),('ch','churches_per_10000'),('ppc','residents_per_church_15min_walk'),('beyond','no_church_15min_walk_pct'),('gap','gap_index')]
with open(O+'grand_geneve_areas.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['unit_id','name','commune','area_group','canton_or_departement','country']+[k[1] for k in K]+['need_figure_note','gap_rank','gap_rank_low','gap_rank_high','part_need','part_residents_per_church','part_growth','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr') or ['','','',['','','']]
        fl=(m['sa']+m['pov'])[3:] if len(m['sa'])>3 or len(m['pov'])>3 else []
        note={'c':'group average','v':'City of Geneva figure'}.get((m['sa'][3] if len(m['sa'])>3 else m['pov'][3] if len(m['pov'])>3 else ''),'')
        w.writerow([p['id'],p['n'],p['cm'],p['b'],p['r'],p['cy']]+[m[k][0] if m[k][0] is not None else '' for k,_ in K]+[note,gr[0],gr[1],gr[2]]+gr[3]+['yes' if p['cc']=='l' else ''])
print('ok',os.path.getsize(R+'geneva/index.html'),os.path.getsize(R+'geneva/d.js'))
