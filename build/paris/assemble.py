import json,sys,os,csv
sys.path.insert(0,'/tmp/pa/build')
from site_text import FA
R='/home/user/freddylaw17.github.io/';S='/tmp/pa/site/'
D=json.load(open('/tmp/pa/D.json'))
N=len(D['cong']);NB=len(D['boro']);NRES=sum(1 for f in D['nta']['features'] if f['properties']['res'])
sg=open(R+'singapore/index.html').read()
style=open(S+'style.html').read(); leaflet=open(S+'leaflet.html').read()
CFG={'en':dict(url='https://churchmaps.org/paris/',other='/paris/fr/',otherl='Version française',dl='data/',dpath='d.js',lang='en',loc='en_GB',
   title=f'Paris church map: {N:,} churches in Paris and the inner ring | Church Maps',
   h=f'Map of {N:,} churches in Paris and the inner ring, by neighbourhood',
   desc=f"Free map of {N:,} churches in Paris, Hauts-de-Seine, Seine-Saint-Denis and Val-de-Marne, for churches, parishes, mission groups and researchers planning where to serve. Covers churches with a public source (INSEE Sirene register and OpenStreetMap) across {NB} communes and arrondissements and {NRES:,} neighbourhoods, with residents, poverty, social housing, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."),
 'fr':dict(url='https://churchmaps.org/paris/fr/',other='/paris/',otherl='English version',dl='../data/',dpath='../d.js',lang='fr',loc='fr_FR',
   title=f'Carte des églises de Paris : {N:,} églises à Paris et en petite couronne | Church Maps'.replace(',','\u202f'),
   h=f'Carte de {N:,} églises à Paris et en petite couronne, par quartier'.replace(',','\u202f'),
   desc=f"Carte libre et gratuite de {N:,} églises à Paris, dans les Hauts-de-Seine, la Seine-Saint-Denis et le Val-de-Marne, pour les églises, paroisses, œuvres et chercheurs qui préparent leur action. Églises ayant une source publique (répertoire Sirene de l'INSEE et OpenStreetMap) dans {NB} communes et arrondissements et {NRES:,} quartiers IRIS, avec habitants, pauvreté, logement social, croissance, accès à pied et un indice d'écart de présence d'églises. Un répertoire sourcé aux lacunes déclarées.".replace(',','\u202f',2))}
def head(l):
    c=CFG[l]
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":c['url'],"url":c['url'],"name":c['h'],"inLanguage":l,"dateModified":"2026-12-22","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/paris/#dataset","name":"Paris Churches and Paris Data" if l=='en' else "Églises de Paris et données de Paris","url":c['url'],"description":c['desc'],"version":"1.0","dateModified":"2026-12-22","datePublished":"2026-12-22","inLanguage":l,"isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Paris, Hauts-de-Seine, Seine-Saint-Denis, Val-de-Marne"},"temporalCoverage":"2016/2026"}]}
    return f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{c['desc']}">
<link rel="canonical" href="{c['url']}">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/paris/"><link rel="alternate" hreflang="fr" href="https://churchmaps.org/paris/fr/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/paris/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{c['title']}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="{c['h']}">
<meta property="og:description" content="{c['desc']}">
<meta property="og:url" content="{c['url']}"><meta property="og:image" content="https://churchmaps.org/previews/paris.png"><meta property="og:locale" content="{c['loc']}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
def page(l,body,app):
    c=CFG[l]
    app=app.replace('/*FINDINGS_ABOUT*/',FA[l])
    o='fr' if l=='en' else 'en'
    lab={'fr':('Français','Voir cette carte en français'),'en':('English','View this map in English')}[o]
    btn=f'<a class="uxcopy uxlang" id="uxlang" href="{c["other"]}" hreflang="{o}" lang="{o}" data-short="{o.upper()}" title="{lab[1]}" aria-label="{lab[1]}">{lab[0]}</a>'
    body=body.replace('<button type="button" class="uxcopy" id="uxcopy">',btn+'<button type="button" class="uxcopy" id="uxcopy">',1)
    assert 'id="uxlang"' in body
    app+="\n$('#uxlang').addEventListener('click',e=>{e.currentTarget.href=OTHER+location.hash});"
    pre=f"const OTHER='{c['other']}',OTHERL='{c['otherl']}',DL='{c['dl']}';\n"
    return head(l)+style+'<style>.uxlang{text-decoration:none;display:inline-flex;align-items:center;margin-right:8px}@media(max-width:600px){.uxhdr{gap:6px}.uxhdr .uxcopy{padding:8px 9px}.uxlang{font-size:0;margin-right:0}.uxlang::after{content:attr(data-short);font-size:14px}}</style>\n'+body+'\n'+leaflet+f'\n<script src="{c["dpath"]}"></script>\n<script>\n'+pre+app+'\n</script>\n<script src="/vendor/track.js" data-map="Paris"></script>\n</body>\n</html>\n'
if __name__=='__main__':
    os.makedirs(R+'paris/fr',exist_ok=True)
    open(R+'paris/d.js','w').write('const D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n')
    en=page('en',open(S+'body_en.html').read(),open(S+'app_en.js').read()); open(R+'paris/index.html','w').write(en)
    if os.path.exists(S+'body_fr.html'):
        fr=page('fr',open(S+'body_fr.html').read(),open(S+'app_fr.js').read()); open(R+'paris/fr/index.html','w').write(fr)
    print('ok')
