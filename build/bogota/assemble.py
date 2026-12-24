import json,sys,os,csv
sys.path.insert(0,'/tmp/mx/build')
from site_page import build,D
R='/home/user/freddylaw17.github.io/';S='/tmp/mx/site/'
N=len(D['cong']);NB=len(D['boro']);NALL=len(D['nta']['features'])
style=open(S+'style.html').read(); leaflet=open(S+'leaflet.html').read()
CFG={'en':dict(url='https://churchmaps.org/mexico-city/',other='/mexico-city/es/',otherl='Versión en español',dl='data/',dpath='d.js',loc='en_GB',
   title=f'Mexico City church map: {N:,} churches in the 16 alcaldías | Church Maps',
   h=f'Map of {N:,} churches in Mexico City, by neighbourhood',
   name='Mexico City Churches and Mexico City Data',
   desc=f"Free map of {N:,} churches in Mexico City, for churches, parishes, mission groups and researchers planning where to serve. Covers churches with a public source (INEGI DENUE and OpenStreetMap) across the {NB} alcaldías and {NALL:,} census tracts, with residents, religion in the 2020 census, schooling, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."),
 'es':dict(url='https://churchmaps.org/mexico-city/es/',other='/mexico-city/',otherl='English version',dl='../data/',dpath='../d.js',loc='es_MX',
   title=f'Mapa de iglesias de la Ciudad de México: {N:,} iglesias en las 16 alcaldías | Church Maps',
   h=f'Mapa de {N:,} iglesias de la Ciudad de México, por zona',
   name='Iglesias de la Ciudad de México y datos de la ciudad',
   desc=f"Mapa libre y gratuito de {N:,} iglesias de la Ciudad de México, para iglesias, parroquias, grupos misioneros e investigadores que planean dónde servir. Iglesias con fuente pública (DENUE del INEGI y OpenStreetMap) en las {NB} alcaldías y {NALL:,} AGEB, con habitantes, religión en el Censo 2020, escolaridad, crecimiento, acceso a pie y un índice de brecha de presencia de iglesias. Un directorio con fuentes y vacíos declarados.")}
def head(l):
    c=CFG[l]
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":c['url'],"url":c['url'],"name":c['h'],"inLanguage":l,"dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/mexico-city/#dataset","name":c['name'],"url":c['url'],"description":c['desc'],"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":l,"isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Mexico City (Ciudad de México), 16 alcaldías"},"temporalCoverage":"2010/2026"}]}
    return f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{c['desc']}">
<link rel="canonical" href="{c['url']}">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/mexico-city/"><link rel="alternate" hreflang="es" href="https://churchmaps.org/mexico-city/es/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/mexico-city/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{c['title']}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="{c['h']}">
<meta property="og:description" content="{c['desc']}">
<meta property="og:url" content="{c['url']}"><meta property="og:image" content="https://churchmaps.org/previews/mexico-city.png"><meta property="og:locale" content="{c['loc']}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
def page(l):
    c=CFG[l]; app,body=build(l)
    assert 'id="uxlang"' in body
    app+="\n$('#uxlang').addEventListener('click',e=>{e.currentTarget.href=OTHER+location.hash});"
    pre=f"const OTHER='{c['other']}',OTHERL='{c['otherl']}',DL='{c['dl']}';\n"
    return head(l)+style+'\n'+body+'\n'+leaflet+f'\n<script src="{c["dpath"]}"></script>\n<script>\n'+pre+app+'\n</script>\n<script src="/vendor/track.js" data-map="Mexico City"></script>\n</body>\n</html>\n'
if __name__=='__main__':
    os.makedirs(R+'mexico-city/es',exist_ok=True)
    open(R+'mexico-city/d.js','w').write('const D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n')
    open(R+'mexico-city/index.html','w').write(page('en'))
    open(R+'mexico-city/es/index.html','w').write(page('es'))
    print('ok',N)
