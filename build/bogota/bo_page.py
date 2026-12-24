# Build /bogota/ (English) and /bogota/es/ (Spanish) from the Paris template pages.
import json,sys,os,re
sys.path.insert(0,'/tmp/bo/build')
from bo_strings import *
from churches import LANGS
R='/home/user/site/';S='/tmp/bo/site/';B='/tmp/bo/build/'
D=json.load(open('/tmp/bo/work/D.json'))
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
    for t in BODY: b=sub(b,t[0],t[k].replace('NRES',f'{NRES:,}' if l=='en' else f'{NRES:,}'.replace(',','.')).replace('NALL',f'{NALL:,}' if l=='en' else f'{NALL:,}'.replace(',','.')),'body')
    N=len(D['cong']);nd=sum(1 for c in D['cong'] if c['ti'] in 'ag');nv=sum(1 for c in D['cong'] if c['ti']=='v');ns_=N-nd-nv
    if l=='en': ns=f'<h1>Bogotá Churches and Bogotá Data</h1><p>A free, open map of {N:,} churches with a public source in the 20 localidades of Bogotá: {nd:,} from the Archdiocese of Bogotá parish directory or the city’s own data, {ns_:,} from OpenStreetMap and {nv:,} from online listings only, across {NALL:,} cadastral sectors. Neighbourhood colours show residents, socio-economic strata, schooling, growth in built area, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. Colombia’s census asks no religion question. The interactive map needs JavaScript. <a href="/bogota/es/" hreflang="es" lang="es">Versión en español</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p>'
    else: ns=f'<h1>Iglesias de Bogotá y datos de la ciudad</h1><p>Un mapa libre y gratuito de {N:,} iglesias con fuente pública en las 20 localidades de Bogotá: {nd:,} del directorio de parroquias de la Arquidiócesis de Bogotá o de datos del Distrito, {ns_:,} de OpenStreetMap y {nv:,} solo de listados en línea, en {NALL:,} sectores catastrales. Los colores muestran habitantes, estratos, educación, crecimiento del área construida, acceso a pie a las iglesias y un índice de brecha de presencia de iglesias.</p><p>Es un directorio con fuentes y vacíos declarados, no un censo. El censo de Colombia no pregunta la religión. El mapa interactivo necesita JavaScript. <a href="/bogota/" hreflang="en" lang="en">English version</a></p><p>También: <a href="/mexico-city/es/">mapa de iglesias de la Ciudad de México</a> · <a href="/">Church Maps</a>. Hecho por Freddy Law.</p>'
    if l=='es': ns=ns.replace(f'{N:,}',f'{N:,}'.replace(',','.')).replace(f'{nd:,}',f'{nd:,}'.replace(',','.')).replace(f'{nv:,}',f'{nv:,}'.replace(',','.')).replace(f'{NALL:,}',f'{NALL:,}'.replace(',','.'))
    ns+='<p class="seo-links"><a href="/bogota/facts/">Key facts</a></p>'
    b=re.sub(r'(<noscript><div[^>]*>).*?(</div></noscript>)',lambda m:m.group(1)+ns+m.group(2),b,count=1,flags=re.S)
    if l=='es':
        a=sub(a,"setTimeout(()=>$('#uxcopy').textContent='Copiar enlace',1500)","setTimeout(()=>$('#uxcopy').innerHTML='Copiar<span class=\"lg\"> enlace</span>',1500)",'es copy')
        b=sub(b,'id="uxcopy">Copiar enlace</button>','id="uxcopy">Copiar<span class="lg"> enlace</span></button>','es copy body')
    return consts+a,b
if __name__=='__main__':
    for l in ('en','es'):
        a,b=build(l); open(S+'app_'+l+'.js','w').write(a); open(S+'body_'+l+'.html','w').write(b)
        left=[w for w in ['Paris','Sirene','INSEE','IRIS','commune','Commune','arrondissement','Île-de-France','€','INEGI','DENUE','AGEB','Mexico','México','alcald','Métro','RER','Grand Paris'] if w in a+b]
        print(l,len(a),len(b),'leftover:',left)
