# geocode Russian street addresses against OSM address points of the Moscow extract (fallback: Nominatim, 1 request/second)
import json,re,time,subprocess,urllib.parse,os
W='/tmp/mo/'
TYPES=r'\b(улица|ул|переулок|пер|проспект|пр-т|просп|пр|проезд|шоссе|ш|бульвар|б-р|набережная|наб|площадь|пл|тупик|аллея|микрорайон|мкр)\b\.?'
def nst(s):
    s=s.lower().replace('ё','е');s=re.sub(TYPES,' ',s);s=re.sub(r'[^0-9а-яa-z-]+',' ',s);return ' '.join(sorted(s.split()))
def nhn(h):
    h=h.lower().replace('ё','е');h=re.sub(r'(строение|стр\.?|с\.)\s*',' с',h);h=re.sub(r'(корпус|корп\.?|к\.)\s*',' к',h)
    h=re.sub(r'\bдом\b|\bд\.?',' ',h);h=re.sub(r'[\s,]+','',h);return h
IDX={}
for pc,st,hn,la,lo in json.load(open(W+'osm_addr.json')):
    IDX.setdefault((nst(st),nhn(hn)),(la,lo))
CACHE=W+'raw/nominatim_cache.json';NC=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def split(addr):
    a=re.sub(r'^\s*(\d{6},?\s*)?(россия,?\s*)?(г\.\s*)?москва,?\s*','',addr.strip(),flags=re.I)
    a=re.sub(r'\bг\.\s*москва,?','',a,flags=re.I).strip(' ,')
    m=re.match(r'(.+?),?\s*(?:д\.|дом)?\s*(\d+[а-яА-Я]?(?:/\d+[а-яА-Я]?)?(?:[ ,]*(?:корпус|корп\.?|к\.?|стр\.?|строение|с\.)\s*\d+)*)',a)
    return (m.group(1),m.group(2)) if m else (a,'')
def geocode(addr):
    st,hn=split(addr)
    for h in (nhn(hn),re.sub(r'(к|с)\d+$','',nhn(hn)),re.sub(r'[а-я]$','',re.sub(r'(к|с)\d+$','',nhn(hn)))):
        if (nst(st),h) in IDX: return IDX[(nst(st),h)],'osm-address'
    q='Москва, '+st+', '+hn
    if q not in NC:
        u='https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=ru&q='+urllib.parse.quote(q)
        r=subprocess.run(['curl','-s','-m','30','-A','churchmaps-build/1.0 (open data map)',u],capture_output=True,text=True).stdout
        try: NC[q]=json.loads(r)
        except: NC[q]=[]
        json.dump(NC,open(CACHE,'w'),ensure_ascii=False);time.sleep(1.1)
    if NC[q]: return (float(NC[q][0]['lat']),float(NC[q][0]['lon'])),'nominatim'
    return None,None
if __name__=='__main__':
    for a in ['Москва, ул. Красноярская, 3, стр. 1','Москва, ул. Коптевская, 30а','Москва, ул. Нагатинская, 9, стр. 3','Москва, ул. Наметкина, 15','г. Москва ул. Островитянова,д. 32а','Москва, Малый Трехсвятительский пер.3','117042, г. Москва, Южнобутовская улица, д.64']:
        print(a,split(a),geocode(a))
