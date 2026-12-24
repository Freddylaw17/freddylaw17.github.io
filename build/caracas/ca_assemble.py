# Assemble caracas/index.html, caracas/es/index.html, caracas/d.js and caracas/data/ from the page drafts.
import json,os,re,math,csv
R='/home/user/freddylaw17.github.io/';S='/tmp/ca/site/'
D=json.load(open('/tmp/ca/work/D.json'))
# station line from nearest Metro line geometry
def dseg(p,a,b):
    k=math.cos(math.radians(10.5));ax,ay=a[0]*k,a[1];bx,by=b[0]*k,b[1];px,py=p[1]*k,p[0]
    dx,dy=bx-ax,by-ay;t=0 if dx==dy==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-ax-t*dx,py-ay-t*dy)*111000
L2S={'El Silencio','Maternidad','Artigas','La Paz','La Yaguara','Carapita','Antímano','Mamera','Ruiz Pineda','Caricuao','Zoológico','Las Adjuntas'};L4S={'Teatros','Nuevo Circo','Parque Central','Zona Rental'}
ML=[l for l in D['lay']['lines'] if l['n'].startswith('Metro Line')]
for s in D['lay']['st']:
    best=min(((min(dseg(s,g[i],g[i+1]) for g in l['g'] for i in range(len(g)-1)),l['n']) for l in ML))
    s[3]=best[1] if best[0]<400 else 'Metro'
    if s[2] in L2S: s[3]='Metro Line 2'
    if s[2] in L4S: s[3]='Metro Line 4'
    if s[2]=='Capuchinos': s[3]='Metro Lines 2 and 4'
    if s[2]=='Bello Monte': s[3]='Metro Line 5'
    s[4]=1 if s[3]=='Metro Line 1' else 0
from collections import Counter;print(Counter(s[3] for s in D['lay']['st']))
def clean(n):
    n=n.strip().strip('"').strip()
    n=re.sub(r'(?<=[a-záéíóúñü])([ÁÉÍÓÚÑÜ][A-ZÁÉÍÓÚÑÜ]*)',lambda m:m.group(0).lower(),n)
    return n
for c in D['cong']:
    c['n']=clean(c['n'])
    if re.search(r'hotmail|gmail|yahoo|outlook|live\.com|icloud|claude\.ai',c.get('w','') or '',re.I): c['w']=''
    c['a']=''
N=len(D['cong']);NALL=len(D['nta']['features'])
os.makedirs(R+'caracas/es',exist_ok=True)
open(R+'caracas/d.js','w').write('const D='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
json.dump(D,open('/tmp/ca/work/D_final.json','w'),ensure_ascii=False)
def head(l):
    n=f'{N:,}';na=f'{NALL:,}'
    if l=='en':
        desc=f'Free map of {n} churches in Caracas, for churches, parishes, mission groups and researchers planning where to serve.'
        long=desc+f' Covers churches with a public source (Catholic parish lists, OpenStreetMap, Wikidata and online listings) across the 5 municipalities and 32 parishes of Caracas and {na} small areas, with residents (a 2026 model on Census 2011 parish shares), walking access and a Church Presence Gap Index. A sourced directory with stated gaps.'
        title=f'Caracas church map: {n} churches in Caracas | Church Maps';ogt=f'Map of {n} churches in Caracas, by area';url='https://churchmaps.org/caracas/';loc='en_GB';name='Caracas Churches and Caracas Data';place='Caracas (5 municipalities, 32 parishes), Venezuela'
    else:
        desc=f'Mapa libre y gratuito de {n} iglesias de Caracas, para iglesias, parroquias, grupos misioneros e investigadores que planean dónde servir.'
        long=desc+f' Iglesias con fuente pública (listas de parroquias católicas, OpenStreetMap, Wikidata y listados en línea) en los 5 municipios y 32 parroquias de Caracas y {na.replace(",",".")} zonas pequeñas, con habitantes (un modelo 2026 sobre los pesos parroquiales del Censo 2011), acceso a pie y un índice de brecha de presencia de iglesias. Un directorio con fuentes y vacíos declarados.'
        title=f'Mapa de iglesias de Caracas: {n} iglesias | Church Maps';ogt=f'Mapa de {n} iglesias de Caracas, por zona';url='https://churchmaps.org/caracas/es/';loc='es_VE';name='Iglesias de Caracas y datos de la ciudad';place='Caracas (5 municipios, 32 parroquias), Venezuela'
    assert len(desc)<=160,len(desc)
    dist=[{"@type":"DataDownload","name":f,"encodingFormat":t,"contentUrl":"https://churchmaps.org/caracas/data/"+f} for f,t in [('caracas_churches.csv','text/csv'),('caracas_churches.geojson','application/geo+json'),('caracas_areas.csv','text/csv')]]
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":url,"url":url,"name":ogt,"inLanguage":l,"dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":url+"#dataset","name":name,"url":url,"description":long,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":l,"isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":place},"temporalCoverage":"2011/2026","distribution":dist,"subjectOf":{"@type":"WebPage","url":"https://churchmaps.org/caracas/facts/"},"keywords":["churches","church map","church planting","mission","census","open data"]}]}
    e=lambda s:s.replace('&','&amp;').replace('"','&quot;')
    return f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/caracas/"><link rel="alternate" hreflang="es" href="https://churchmaps.org/caracas/es/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/caracas/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{e(title)}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="{e(ogt)}">
<meta property="og:description" content="{e(long)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://churchmaps.org/previews/caracas.png"><meta property="og:locale" content="{loc}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False,separators=(',',':'))}</script>
'''
for l in ('en','es'):
    src=open(S+'page_'+l+'.html').read().split('\n')
    i_ld=next(i for i,x in enumerate(src) if x.startswith('<script type="application/ld+json">'))
    out=head(l)+'\n'.join(src[i_ld+1:])
    out=out.replace("$('#xst').options[2].textContent='Metro Lines 1 to 4 only ('","$('#xst').options[2].textContent='Metro Line 1 only ('").replace("'Solo Líneas 1 a 4 del Metro ('","'Solo Línea 1 del Metro ('")
    out=out.replace('<option value="ada">Metro Lines 1 to 4 only</option>','<option value="ada">Metro Line 1 only</option>').replace('<option value="ada">Solo Líneas 1 a 4 del Metro</option>','<option value="ada">Solo Línea 1 del Metro</option>')
    p=R+('caracas/index.html' if l=='en' else 'caracas/es/index.html'); open(p,'w').write(out); print(p,len(out))
# downloads
O=R+'caracas/data/';os.makedirs(O,exist_ok=True)
FAM={f[0]:f[1] for f in D['fam']}
PL={'building':'church building (OpenStreetMap or Wikidata)','address':'parish list point (GCatholic)','point':'parish list point (GCatholic)','listing':'online listing point (Overture Maps)'}
TI={'a':'Catholic parish list (GCatholic)','g':'Catholic parish list (GCatholic)','s':'OpenStreetMap or Wikidata only','v':'online listing only (Overture Maps)'}
SRN={'G':'GCatholic','W':'Wikidata','O':'OpenStreetMap','V':'online listing'}
DSN={'a':'Catholic parish list','n':'church name','t':'territory (Catholic diocese)','w':'church website','o':'OpenStreetMap tag','':''}
H=['id','name','family','denomination_or_network','denomination_source','tradition','parish','municipality','area','hex_code','languages','placed','evidence','all_sources','website','latitude','longitude']
BM={b['properties']['n']:b['properties'].get('prov','') for b in (D['boro']['features'] if isinstance(D['boro'],dict) else D['boro'])}
rows=[]
for c in sorted(D['cong'],key=lambda c:c['n']):
    rows.append([c['id'],c['n'],FAM[c['g']],c['dn'],DSN.get(c['ds'],c['ds']),c['t'],c['b'],BM.get(c['b'],''),c['nt'],c['ni'],'; '.join(c['lt']),PL.get(c['p'],c['p']),TI[c['ti']],'; '.join(SRN[x] for x in c['sr']),c['w'],c['la'],c['lo']])
with open(O+'caracas_churches.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(H);w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r[-1],r[-2]]},'properties':dict(zip(H[:-2],r[:-2]))} for r in rows]
json.dump({'type':'FeatureCollection','features':fs},open(O+'caracas_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
K=['pop','dens','u15','o65','ch','ppc','beyond','gap']
NAMES={'pop':'residents_2026_model','dens':'residents_per_hectare','u15':'municipality_aged_under_15_pct_2011','o65':'municipality_aged_65_plus_pct_2011','ch':'churches_per_10000','ppc':'residents_per_church_15min_walk','beyond':'no_church_15min_walk_pct','gap':'gap_index'}
cnt={}
for c in D['cong']: cnt[c['ni']]=cnt.get(c['ni'],0)+1
with open(O+'caracas_areas.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['hex_code','area','parish','municipality','residential']+[NAMES[k] for k in K]+['gap_rank','gap_rank_p5','gap_rank_p95','gap_part_residents_per_church','gap_part_residents_beyond_walk','gap_robust_top_fifth','churches_on_map'])
    for ft in D['nta']['features']:
        n=ft['properties'];m=n.get('m',{})
        def v(k):
            a=m.get(k)
            if not a or a[0] is None: return ''
            return round(a[0]) if k=='pop' else round(a[0],2)
        gr=n.get('gr')
        w.writerow([n['id'],n['n'],n['b'],BM.get(n['b'],''),int(bool(n.get('res')))]+[v(k) for k in K]+[*(gr[:3] if gr else ['','','']),*(gr[3] if gr else ['','']),int(n.get('cc')=='l'),cnt.get(n['id'],0)])
print(len(rows),len(fs),'boro map',len(BM))
