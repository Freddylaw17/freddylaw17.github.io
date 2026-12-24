# Build /mexico-city/ (English) and /mexico-city/es/ (Spanish) from the Paris template pages.
import json,sys,os,re
sys.path.insert(0,'/tmp/mx/build')
from site_strings import *
from churches import LANGS
R='/home/user/freddylaw17.github.io/';S='/tmp/mx/site/';B='/tmp/mx/build/'
D=json.load(open('/tmp/mx/work/D.json'))
app0=open(S+'app_paris.js').read(); body0=open(S+'body_paris.html').read()
LGES={en:es for en,es,_ in LANGS}
NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NALL=len(D['nta']['features'])
def sub(s,old,new,what):
    n=s.count(old)
    if n==0: raise SystemExit('MISSING in '+what+': '+old[:120])
    return s.replace(old,new)
def build(l):
    k=1 if l=='en' else 2
    a=app0
    i=a.find('const MEAS=');j=a.find('};',i)+2
    a=a[:i]+(MEAS_EN if l=='en' else MEAS_ES).strip()+a[j:]
    for t in APP: a=sub(a,t[0],t[k],'app')
    i=a.find("<dl><dt>Register</dt>");j=a.find("'</dd></dl>'+\n  ",i)+len("'</dd></dl>'+\n  ")
    assert i>0 and j>i
    a=a[:i-1]+(CARD_EN if l=='en' else CARD_ES)+a[j:]
    i=a.find('function findings(');j=a.find('/* ---------- views')
    a=a[:i]+open(B+('fa_en.js' if l=='en' else 'fa_es.js')).read().strip()+'\n'+a[j:]
    consts=(DS_EN if l=='en' else DS_ES)+'\nconst DNES='+json.dumps(DNES,ensure_ascii=False)+',TRES='+json.dumps(TRES,ensure_ascii=False)+',LGES='+json.dumps(LGES,ensure_ascii=False)+';\n'
    b=body0
    for t in BODY: b=sub(b,t[0],t[k].replace('NRES',f'{NRES:,}').replace('NALL',f'{NALL:,}'),'body')
    nd=sum(1 for c in D['cong'] if c['ti']=='d');N=len(D['cong'])
    if l=='en': ns=f'<h1>Mexico City Churches and Mexico City Data</h1><p>A free, open map of {N:,} churches with a public source in the 16 alcaldías of Mexico City: {nd:,} listed by INEGI in its DENUE directory of establishments and {N-nd:,} from OpenStreetMap only, across {NALL:,} census tracts (AGEB). Neighbourhood colours show residents, religion in the 2020 census, schooling, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/mexico-city/es/" hreflang="es" lang="es">Versión en español</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p>'
    else: ns=f'<h1>Iglesias de la Ciudad de México y datos de la ciudad</h1><p>Un mapa libre y gratuito de {N:,} iglesias con fuente pública en las 16 alcaldías de la Ciudad de México: {nd:,} registradas por el INEGI en el DENUE y {N-nd:,} solo en OpenStreetMap, en {NALL:,} áreas geoestadísticas básicas (AGEB). Los colores muestran habitantes, religión en el Censo 2020, escolaridad, crecimiento, acceso a pie a las iglesias y un índice de brecha de presencia de iglesias.</p><p>Es un directorio con fuentes y vacíos declarados, no un censo. El mapa interactivo necesita JavaScript. <a href="/mexico-city/" hreflang="en" lang="en">English version</a></p><p>También: <a href="/madrid/es/">mapa de iglesias de Madrid</a> · <a href="/">Church Maps</a>. Hecho por Freddy Law.</p>'
    ns+='<p class="seo-links"><a href="/mexico-city/facts/">Key facts</a></p>'
    b=re.sub(r'(<noscript><div[^>]*>).*?(</div></noscript>)',lambda m:m.group(1)+ns+m.group(2),b,count=1,flags=re.S)
    if l=='es':
        a=sub(a,"setTimeout(()=>$('#uxcopy').textContent='Copiar enlace',1500)","setTimeout(()=>$('#uxcopy').innerHTML='Copiar<span class=\"lg\"> enlace</span>',1500)",'es copy')
        b=sub(b,'id="uxcopy">Copiar enlace</button>','id="uxcopy">Copiar<span class="lg"> enlace</span></button>','es copy body')
    return consts+a,b
if __name__=='__main__':
    for l in ('en','es'):
        a,b=build(l); open(S+'app_'+l+'.js','w').write(a); open(S+'body_'+l+'.html','w').write(b)
        left=[w for w in ['Paris','Sirene','INSEE','IRIS','commune','Commune','arrondissement','Île-de-France','€'] if w in a+b]
        print(l,len(a),len(b),'leftover:',left)
