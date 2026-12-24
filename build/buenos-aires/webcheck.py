# Fetch the homepage (and an 'about' page when linked) of every church in families V/F/T with a website; look for a named network.
import json,re,sys,concurrent.futures as cf,subprocess,unicodedata
sys.path.insert(0,'/tmp/ba/build');from classify import norm
C=json.load(open('/tmp/ba/churches0.json'))
NET=[('G',r'ASAMBLEAS? DE DIOS|\bUAD\b'),('B',r'CONVENCION EVANGELICA BAUTISTA|CONFEBA|ASOCIACION BAUTISTA|IGLESIA BAUTISTA|BAUTISTAS'),('W',r'IGLESIA METODISTA|DISCIPULOS DE CRISTO|IGLESIA DEL NAZARENO'),
 ('L',r'IGLESIA EVANGELICA LUTERANA|\bIELU\b|\bIELA\b|IGLESIA EVANGELICA DEL RIO DE LA PLATA|\bIERP\b'),('P',r'PRESBITERIANA|REFORMADA|VALDENSE'),('H',r'HERMANOS LIBRES|ASAMBLEAS? DE HERMANOS'),
 ('T',r'CUADRANGULAR|IGLESIA DE DIOS EN (LA )?ARGENTINA|UNION DE LAS IGLESIAS DE DIOS|MISION CRISTIANA|MOVIMIENTO CRISTIANO Y MISIONERO|VISION DE FUTURO|REY DE REYES|CATEDRAL DE LA FE|ONDAS DE AMOR|FEDERACION CONFRATERNIDAD EVANGELICA PENTECOSTAL|\bFECEP\b|IGLESIA PENTECOSTAL|PENTECOSTAL'),
 ('F',r'ALIANZA CRISTIANA Y MISIONERA|IGLESIA EVANGELICA LIBRE|IGLESIAS DE CRISTO|CONGREGACIONAL'),('D',r'ADVENTISTA'),('M',r'MENONITA'),('N',r'IGLESIA UNIVERSAL|PARE DE SUFRIR')]
def get(u):
    r=subprocess.run(['curl','-s','-L','-m','20','-A','Mozilla/5.0',u],capture_output=True)
    return r.stdout.decode('utf8','ignore')
def txt(h): return norm(re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S|re.I).replace('<',' <'))
def check(i):
    c=C[i];u=c['w']
    try:
        h=get(u);t=txt(h)
        m=re.search(r'href="([^"]*(nosotros|quienes|about|historia|creemos|somos)[^"]*)"',h,re.I)
        if m:
            v=m.group(1);v=v if v.startswith('http') else u.rstrip('/')+'/'+v.lstrip('/')
            t+=' '+txt(get(v))
    except Exception as e: return i,None,''
    hits=[(k,re.search(p,t).group(0)) for k,p in NET if re.search(p,t)]
    return i,hits,len(t)
idx=[i for i,c in enumerate(C) if c['g'] in ('V','F','T') and c['w'] and not re.search(r'facebook|instagram|youtube|goo\.gl|maps\.app|wix\.com/[a-z]+$',c['w'])]
print('checking',len(idx))
out={}
with cf.ThreadPoolExecutor(24) as ex:
    for i,h,n in ex.map(check,idx): out[i]=dict(n=C[i]['n'],w=C[i]['w'],g=C[i]['g'],hits=h,len=n)
json.dump(out,open('/tmp/ba/webcheck.json','w'),ensure_ascii=False,indent=0)
print(sum(1 for v in out.values() if v['hits']))
