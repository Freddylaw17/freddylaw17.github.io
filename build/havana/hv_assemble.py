# Assemble havana/index.html, havana/es/index.html, havana/d.js and havana/data/ from the page drafts.
import json,os,re,math,csv
R='/home/user/freddylaw17.github.io/';S='/tmp/hv/site/'
D=json.load(open('/tmp/hv/work/D.json'))
def clean(n):
    n=n.strip().strip('"').strip()
    n=re.sub(r'(?<=[a-záéíóúñü])([ÁÉÍÓÚÑÜ][A-ZÁÉÍÓÚÑÜ]*)',lambda m:m.group(0).lower(),n)
    return n
for c in D['cong']:
    c['n']=clean(c['n'])
    if re.search(r'hotmail|gmail|yahoo|outlook|live\.com|icloud|claude\.ai',c.get('w','') or '',re.I): c['w']=''
    c['a']=''
N=len(D['cong']);NALL=len(D['nta']['features'])
os.makedirs(R+'havana/es',exist_ok=True)
open(R+'havana/d.js','w').write('const D='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
json.dump(D,open('/tmp/hv/work/D_final.json','w'),ensure_ascii=False)
def head(l):
    n=f'{N:,}';na=f'{NALL:,}'
    if l=='en':
        desc=f'Free map of {n} public churches in Havana, Cuba, for churches, mission groups and researchers planning where to serve.'
        long=desc+f' Catholic churches and churches of denominations recognised in Cuba, at public church buildings only (house churches are never shown), with a public source (the Catholic church list, OpenStreetMap, Wikidata and online listings) across the 15 municipalities of Havana and {na} small areas, with residents (a model dated the end of 2023 on ONEI figures), walking access and a Church Presence Gap Index. A sourced directory with stated gaps.'
        title=f'Havana church map: {n} public churches in Havana | Church Maps';ogt=f'Map of {n} public churches in Havana, by area';url='https://churchmaps.org/havana/';loc='en_GB';name='Havana Churches and Havana Data';place='Havana (La Habana province, 15 municipalities), Cuba'
    else:
        desc=f'Mapa libre y gratuito de {n} templos públicos de La Habana, Cuba, para iglesias, grupos misioneros e investigadores que planean dónde servir.'
        long=desc+f' Iglesias católicas e iglesias de denominaciones reconocidas en Cuba, solo en templos públicos (nunca casas culto), con fuente pública (lista de iglesias católicas, OpenStreetMap, Wikidata y listados en línea) en los 15 municipios de La Habana y {na.replace(",",".")} zonas pequeñas, con habitantes (un modelo al cierre de 2023 sobre cifras de la ONEI), acceso a pie y un índice de brecha de presencia de iglesias. Un directorio con fuentes y vacíos declarados.'
        title=f'Mapa de iglesias de La Habana: {n} templos públicos | Church Maps';ogt=f'Mapa de {n} templos públicos de La Habana, por zona';url='https://churchmaps.org/havana/es/';loc='es_ES';name='Iglesias de La Habana y datos de la ciudad';place='La Habana (provincia, 15 municipios), Cuba'
    assert len(desc)<=160,len(desc)
    dist=[{"@type":"DataDownload","name":f,"encodingFormat":t,"contentUrl":"https://churchmaps.org/havana/data/"+f} for f,t in [('havana_churches.csv','text/csv'),('havana_churches.geojson','application/geo+json'),('havana_areas.csv','text/csv')]]
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":url,"url":url,"name":ogt,"inLanguage":l,"dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":url+"#dataset","name":name,"url":url,"description":long,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":l,"isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":place},"temporalCoverage":"2022/2026","distribution":dist,"subjectOf":{"@type":"WebPage","url":"https://churchmaps.org/havana/facts/"},"keywords":["churches","church map","church planting","mission","census","open data"]}]}
    e=lambda s:s.replace('&','&amp;').replace('"','&quot;')
    return f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/havana/"><link rel="alternate" hreflang="es" href="https://churchmaps.org/havana/es/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/havana/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{e(title)}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="{e(ogt)}">
<meta property="og:description" content="{e(long)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://churchmaps.org/previews/havana.png"><meta property="og:locale" content="{loc}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False,separators=(',',':'))}</script>
'''
for l in ('en','es'):
    src=open(S+'page_'+l+'.html').read().split('\n')
    i_ld=next(i for i,x in enumerate(src) if x.startswith('<script type="application/ld+json">'))
    out=head(l)+'\n'.join(src[i_ld+1:])
    p=R+('havana/index.html' if l=='en' else 'havana/es/index.html'); open(p,'w').write(out); print(p,len(out))
# downloads
O=R+'havana/data/';os.makedirs(O,exist_ok=True)
FAM={f[0]:f[1] for f in D['fam']}
PL={'building':'church building (OpenStreetMap or Wikidata)','address':'church list point (GCatholic)','point':'church list point (GCatholic)','listing':'online listing point (Overture Maps)'}
TI={'a':'Catholic church list (GCatholic)','g':'Catholic church list (GCatholic)','s':'OpenStreetMap or Wikidata only','v':'online listing only (Overture Maps)'}
SRN={'G':'GCatholic','W':'Wikidata','O':'OpenStreetMap','V':'online listing'}
DSN={'a':'Catholic church list','n':'church name','t':'territory (Catholic archdiocese)','w':'church website','o':'OpenStreetMap tag','':''}
H=['id','name','family','denomination','denomination_source','tradition','municipality','province','area','hex_code','languages','placed','evidence','all_sources','website','latitude','longitude']
BM={b['properties']['n']:b['properties'].get('prov','') for b in (D['boro']['features'] if isinstance(D['boro'],dict) else D['boro'])}
rows=[]
for c in sorted(D['cong'],key=lambda c:c['n']):
    rows.append([c['id'],c['n'],FAM[c['g']],c['dn'],DSN.get(c['ds'],c['ds']),c['t'],c['b'],BM.get(c['b'],''),c['nt'],c['ni'],'; '.join(c['lt']),PL.get(c['p'],c['p']),TI[c['ti']],'; '.join(SRN[x] for x in c['sr']),c['w'],c['la'],c['lo']])
with open(O+'havana_churches.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(H);w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r[-1],r[-2]]},'properties':dict(zip(H[:-2],r[:-2]))} for r in rows]
json.dump({'type':'FeatureCollection','features':fs},open(O+'havana_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
K=['pop','dens','u15','o65','ch','ppc','beyond','gap']
NAMES={'pop':'residents_model_end_2023','dens':'residents_per_hectare','u15':'municipality_aged_under_15_pct_2019','o65':'municipality_aged_65_plus_pct_2019','ch':'churches_per_10000','ppc':'residents_per_church_15min_walk','beyond':'no_church_15min_walk_pct','gap':'gap_index'}
cnt={}
for c in D['cong']: cnt[c['ni']]=cnt.get(c['ni'],0)+1
with open(O+'havana_areas.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['hex_code','area','municipality','province','residential']+[NAMES[k] for k in K]+['gap_rank','gap_rank_p5','gap_rank_p95','gap_part_residents_per_church','gap_part_residents_beyond_walk','gap_robust_top_fifth','churches_on_map'])
    for ft in D['nta']['features']:
        n=ft['properties'];m=n.get('m',{})
        def v(k):
            a=m.get(k)
            if not a or a[0] is None: return ''
            return round(a[0]) if k=='pop' else round(a[0],2)
        gr=n.get('gr')
        w.writerow([n['id'],n['n'],n['b'],BM.get(n['b'],''),int(bool(n.get('res')))]+[v(k) for k in K]+[*(gr[:3] if gr else ['','','']),*(gr[3] if gr else ['','']),int(n.get('cc')=='l'),cnt.get(n['id'],0)])
print(len(rows),len(fs),'boro map',len(BM))
