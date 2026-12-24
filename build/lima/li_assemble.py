import json,os,re
R='/home/user/site/';S='/tmp/li/site/'
D=json.load(open('/tmp/li/work/D.json'))
L2={'Hermilio Valdizán','Colectora Industrial','Mercado Santa Anita','Óvalo Santa Anita','Evitamiento'}
for s in D['lay']['st']:
    if s[2]=='Estacion La Cultura': s[2]='La Cultura'
    s[3]='Metro Line 2' if s[2] in L2 else 'Metro Line 1'; s[4]=0 if s[2] in L2 else 1
def clean(n):
    n=n.strip()
    if n.startswith('"') and n.endswith('"'): n=n[1:-1].strip()
    if n.startswith('"') and n.count('"')%2: n=n[1:]
    if n.endswith('"') and n.count('"')%2: n=n[:-1]
    n=re.sub(r'(?<=[a-záéíóúñü])([ÁÉÍÓÚÑÜ][A-ZÁÉÍÓÚÑÜ]*)',lambda m:m.group(0).lower(),n)
    return n
for c in D['cong']:
    c['n']=clean(c['n'])
    if re.search(r'hotmail|gmail|yahoo|outlook|live\.com|icloud|claude\.ai',c.get('w','') or '',re.I): c['w']=''
N=len(D['cong']);NALL=len(D['nta']['features'])
os.makedirs(R+'lima/es',exist_ok=True)
open(R+'lima/d.js','w').write('const D='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
json.dump(D,open('/tmp/li/work/D_final.json','w'),ensure_ascii=False)
def head(l):
    n=f'{N:,}';na=f'{NALL:,}'
    if l=='en':
        desc=f'Free map of {n} churches in Lima and Callao, for churches, parishes, mission groups and researchers planning where to serve.'
        long=desc+f' Covers churches with a public source (Catholic parish lists, OpenStreetMap and online listings) across the 50 districts of Lima Metropolitana and Callao and {na} small areas, with residents (Census 2025), poverty, religion in the 2017 census, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps.'
        title=f'Lima church map: {n} churches in Lima and Callao | Church Maps';ogt=f'Map of {n} churches in Lima and Callao, by area';url='https://churchmaps.org/lima/';loc='en_GB';name='Lima Churches and Lima Data';place='Lima Metropolitana (Province of Lima, 43 districts) and the Constitutional Province of Callao (7 districts), Peru'
    else:
        desc=f'Mapa libre y gratuito de {n} iglesias de Lima y el Callao, para iglesias, parroquias, grupos misioneros e investigadores que planean dónde servir.'
        long=desc+f' Iglesias con fuente pública (listas de parroquias católicas, OpenStreetMap y listados en línea) en los 50 distritos de Lima Metropolitana y el Callao y {na} zonas pequeñas, con habitantes (Censo 2025), pobreza, religión en el Censo 2017, crecimiento, acceso a pie y un índice de brecha de presencia de iglesias. Un directorio con fuentes y vacíos declarados.'
        title=f'Mapa de iglesias de Lima: {n} iglesias en Lima y el Callao | Church Maps';ogt=f'Mapa de {n} iglesias de Lima y el Callao, por zona';url='https://churchmaps.org/lima/es/';loc='es_PE';name='Iglesias de Lima y datos de la ciudad';place='Lima Metropolitana (provincia de Lima, 43 distritos) y la Provincia Constitucional del Callao (7 distritos), Perú'
    assert len(desc)<=160,len(desc)
    dist=[{"@type":"DataDownload","name":f,"encodingFormat":t,"contentUrl":"https://churchmaps.org/lima/data/"+f} for f,t in [('lima_churches.csv','text/csv'),('lima_churches.geojson','application/geo+json'),('lima_areas.csv','text/csv')]]
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":url,"url":url,"name":ogt,"inLanguage":l,"dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":url+"#dataset","name":name,"url":url,"description":long,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":l,"isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":place},"temporalCoverage":"2017/2026","distribution":dist,"subjectOf":{"@type":"WebPage","url":"https://churchmaps.org/lima/facts/"},"keywords":["churches","church map","church planting","mission","census","open data"]}]}
    e=lambda s:s.replace('&','&amp;').replace('"','&quot;')
    return f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/lima/"><link rel="alternate" hreflang="es" href="https://churchmaps.org/lima/es/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/lima/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{e(title)}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="{e(ogt)}">
<meta property="og:description" content="{e(long)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://churchmaps.org/previews/lima.png"><meta property="og:locale" content="{loc}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False,separators=(',',':'))}</script>
'''
for l in ('en','es'):
    src=open(R+('bogota/index.html' if l=='en' else 'bogota/es/index.html')).read().split('\n')
    i_ld=next(i for i,x in enumerate(src) if x.startswith('<script type="application/ld+json">'))
    i_body=next(i for i,x in enumerate(src) if x=='<body>')
    i_lf=next(i for i,x in enumerate(src) if x.startswith('<script>/* @preserve'))
    i_dj=next(i for i,x in enumerate(src) if x.startswith('<script src="') and 'd.js' in x)
    i_tr=next(i for i,x in enumerate(src) if 'vendor/track.js' in x)
    out=head(l)+'\n'.join(src[i_ld+1:i_body])+'\n'+open(S+'body_'+l+'.html').read().rstrip('\n')+'\n'+'\n'.join(src[i_lf:i_dj])+'\n'+src[i_dj]+'\n<script>\n'+open(S+'app_'+l+'.js').read().strip('\n')+'\n</script>\n<script src="/vendor/track.js" data-map="Lima"></script>\n'+'\n'.join(src[i_tr+1:])
    assert src[i_tr-1]=='</script>' and src[i_dj+1]=='<script>'
    p=R+('lima/index.html' if l=='en' else 'lima/es/index.html'); open(p,'w').write(out); print(p,len(out))
