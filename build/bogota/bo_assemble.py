import json,sys,os,csv
sys.path.insert(0,'/tmp/bo/build')
from bo_page import build,D
R='/home/user/site/';S='/tmp/bo/site/'
N=len(D['cong']);NB=len(D['boro']);NALL=len(D['nta']['features'])
style=open(S+'style.html').read(); leaflet=open(S+'leaflet.html').read()
CFG={'en':dict(url='https://churchmaps.org/bogota/',other='/bogota/es/',otherl='Versión en español',dl='data/',dpath='d.js',loc='en_GB',
   title=f'Bogotá church map: {N:,} churches in the 20 localidades | Church Maps',
   h=f'Map of {N:,} churches in Bogotá, by neighbourhood',
   name='Bogotá Churches and Bogotá Data',
   desc=f"Free map of {N:,} churches in Bogotá, for churches, parishes, mission groups and researchers planning where to serve. Covers churches with a public source (Archdiocese of Bogotá, city data, OpenStreetMap and online listings) across the {NB} localidades and {NALL:,} cadastral sectors, with residents, socio-economic strata, schooling, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."),
 'es':dict(url='https://churchmaps.org/bogota/es/',other='/bogota/',otherl='English version',dl='../data/',dpath='../d.js',loc='es_CO',
   title=f'Mapa de iglesias de Bogotá: {N:,} iglesias en las 20 localidades | Church Maps'.replace(f'{N:,}',f'{N:,}'.replace(',','.')),
   h=f'Mapa de {N:,} iglesias de Bogotá, por sector'.replace(f'{N:,}',f'{N:,}'.replace(',','.')),
   name='Iglesias de Bogotá y datos de la ciudad',
   desc=f"Mapa libre y gratuito de {N:,} iglesias de Bogotá, para iglesias, parroquias, grupos misioneros e investigadores que planean dónde servir. Iglesias con fuente pública (Arquidiócesis de Bogotá, datos del Distrito, OpenStreetMap y listados en línea) en las {NB} localidades y {NALL:,} sectores catastrales, con habitantes, estratos, educación, crecimiento, acceso a pie y un índice de brecha de presencia de iglesias. Un directorio con fuentes y vacíos declarados.".replace(f'{N:,}',f'{N:,}'.replace(',','.')).replace(f'{NALL:,}',f'{NALL:,}'.replace(',','.')))}
def head(l):
    c=CFG[l]
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":c['url'],"url":c['url'],"name":c['h'],"inLanguage":l,"dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/bogota/#dataset","name":c['name'],"url":c['url'],"description":c['desc'],"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":l,"isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Bogotá, Capital District (Bogotá D.C.), 20 localidades"},"temporalCoverage":"2018/2026"}]}
    return f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{c['desc']}">
<link rel="canonical" href="{c['url']}">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/bogota/"><link rel="alternate" hreflang="es" href="https://churchmaps.org/bogota/es/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/bogota/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{c['title']}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="{c['h']}">
<meta property="og:description" content="{c['desc']}">
<meta property="og:url" content="{c['url']}"><meta property="og:image" content="https://churchmaps.org/previews/bogota.png"><meta property="og:locale" content="{c['loc']}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
def page(l):
    c=CFG[l]; app,body=build(l)
    assert 'id="uxlang"' in body
    app+="\n$('#uxlang').addEventListener('click',e=>{e.currentTarget.href=OTHER+location.hash});"
    pre=f"const OTHER='{c['other']}',OTHERL='{c['otherl']}',DL='{c['dl']}';\n"
    return head(l)+style+'\n'+body+'\n'+leaflet+f'\n<script src="{c["dpath"]}"></script>\n<script>\n'+pre+app+'\n</script>\n<script src="/vendor/track.js" data-map="Bogotá"></script>\n</body>\n</html>\n'
if __name__=='__main__':
    os.makedirs(R+'bogota/es',exist_ok=True)
    open(R+'bogota/d.js','w').write('const D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n')
    open(R+'bogota/index.html','w').write(page('en'))
    open(R+'bogota/es/index.html','w').write(page('es'))
    print('ok',N)
