# Merge church sources for Taipei City + New Taipei City -> /tmp/tp/churches0.json
import json,re,csv,sys,math,collections
sys.path.insert(0,'/tmp/tp/build')
from denom import classify
from olc import decode
from shapely import wkt
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
from pyproj import Transformer
A=json.load(open('/tmp/tp/admin.json'))
AREA=unary_union([wkt.loads(a['geom']) for a in A if a['lv']=='4'])
def inside(la,lo): return la is not None and AREA.contains(Point(lo,la))
def norm(s): return re.sub(r'\s+','',(s or '').replace('臺','台').replace('財團法人','').replace('社團法人','').replace('（','(').replace('）',')'))
def short_addr(a):
    # keep the street address up to the house number; drop floor and unit
    a=(a or '').strip().replace(' ','')
    m=re.match(r'^(.*?號)',a)
    a=m.group(1) if m else re.sub(r'\d+樓.*$','',a)
    return re.sub(r'之\d+$','',a)
out=[];left=collections.Counter();leftn=[]
def add(**c):
    f,en,zh=c.pop('cls')
    if f=='x': left[en]+=1;leftn.append((c['n'],en));return None
    c.update(g=f,net=en,netzh=zh);out.append(c);return c
# 1 OursWeb Chinese Church Directory (CCNDA)
OW=json.load(open('/tmp/tp/raw/mi_tpe_rows.json'))+json.load(open('/tmp/tp/raw/mi_ntp_rows.json'))
for r in OW:
    if r['orgprop']!='教會': continue
    la=float(r['lat']) if r['lat'] else None;lo=float(r['lng']) if r['lng'] else None
    if la is None or not inside(la,lo): continue
    nm=norm(r['ocname']);nm=re.sub(r'^(台北市|新北市)(?=.{4})','',nm) if False else nm
    add(n=nm,nick=r['ocnick'],src=['ow'],ow=r['oid'],la=la,lo=lo,p='address',addr=(r['city']+r['town']+short_addr(r['address'])),w=r['url'] if r['url'].startswith('http') else '',cls=classify(r['ocname']+' '+r['ocnick']))
print('OW kept',len(out))
# 2 GCatholic (Archdiocese of Taipei)
GP={g['id']:g for g in json.load(open('/tmp/tp/raw/gc_pages.json'))}
for g in GP.values():
    if not g['pc']: continue
    la,lo=decode(g['pc'])
    if not inside(la,lo): continue
    t=g['title'].split(',')[0].strip()
    if 'Chapel' in g['type'] and 'Parish' not in g['type']: continue
    add(n=t,nick='',src=['gc'],gc=g['id'],la=la,lo=lo,p='address',addr=short_addr(g['addr'].split(',')[0]),w=g['web'],typ=g['type'],cls=('C','Catholic Archdiocese of Taipei','天主教台北總教區'))
print('with GC',len(out))
# 3 OpenStreetMap
O=json.load(open('/tmp/tp/raw/osm_pow.json'))['elements']
OSMDEN={'catholic':'天主教','roman_catholic':'天主教','presbyterian':'長老教會','baptist':'浸信會','lutheran':'信義會','methodist':'衛理公會','quaker':'貴格會','true_jesus':'真耶穌','local_church':'召會','jehovahs_witness':'耶和華見證','mormon':'摩門','latter_day_saints':'摩門','orthodox':'東正教','anglican':'聖公會','seventh_day_adventist':'安息日','bread_of_soul':'靈糧','wesleyan':'循理會','christian_and_missionary_alliance':'宣道會','christian_assembly':'聚會處','reformed':'改革宗','church_of_christ':'基督的教會'}
TREE=None
def rebuild():
    global TREE,PTS
    PTS=[Point(c['lo'],c['la']) for c in out];TREE=STRtree(PTS)
def bigr(s): s=norm(s);return {s[i:i+2] for i in range(len(s)-1)}
def sim(a,b):
    A_,B_=bigr(a),bigr(b)
    return len(A_&B_)/max(1,min(len(A_),len(B_)))
def near(la,lo,m):
    d=m/111000
    return [i for i in TREE.query(Point(lo,la).buffer(d))]
rebuild();osm_add=0;osm_match=0
for e in O:
    t=e.get('tags',{});la=e.get('lat') or e.get('center',{}).get('lat');lo=e.get('lon') or e.get('center',{}).get('lon')
    nm=t.get('name:zh') or t.get('name') or ''
    rel=t.get('religion')
    if rel not in ('christian',None): continue
    if rel is None and not re.search(r'教會|教堂|天主堂|禮拜堂|靈糧',nm): continue
    if not nm or not inside(la,lo): continue
    text=nm+' '+OSMDEN.get(t.get('denomination',''),'')+' '+t.get('name:en','')
    core=lambda x:re.sub(r'(台北市|新北市|中華|台灣|基督教會|基督教|基督|教會)','',x)
    m=[i for i in near(la,lo,150) if sim(nm,out[i]['n']+out[i].get('nick',''))>=0.5 or sim(core(nm),core(out[i]['n']+out[i].get('nick','')))>=0.7] or [i for i in near(la,lo,35)]
    if m:
        c=out[m[0]];c['src'].append('osm');c['osm']=f"{e['type']}/{e['id']}";osm_match+=1
        if e['type']!='node' or t.get('building'): c['la'],c['lo'],c['p']=la,lo,'building'
        continue
    r=add(n=norm(nm),nick=t.get('name:en',''),src=['osm'],osm=f"{e['type']}/{e['id']}",la=la,lo=lo,p='building',addr='',w=t.get('website',''),cls=classify(text))
    if r: osm_add+=1;rebuild()
print('osm matched',osm_match,'added',osm_add)
# 4 City registers: Taipei registered religious bodies (points) + Taipei and New Taipei church foundations (names)
tm=Transformer.from_crs(3826,4326,always_xy=True)
reg_add=0;reg_match=0
for r in csv.DictReader(open('/tmp/tp/raw/tpe_relig.csv',encoding='utf-8-sig')):
    if r['教別'] not in ('基督教','天主教'): continue
    try: lo,la=tm.transform(float(r['X座標']),float(r['Y座標']))
    except Exception: continue
    nm=norm(r['寺廟名稱'])
    core=lambda x:re.sub(r'(台北市|新北市|[^\s]{2}區|中華|台灣|基督教會|基督教|基督|教會)','',x)
    m=[i for i in near(la,lo,400) if sim(nm,out[i]['n']+out[i].get('nick',''))>=0.5 or (sim(core(nm),core(out[i]['n'])+core(out[i].get('nick','')))>=0.6)]
    if not m and (not re.search(r'教會|堂|禮拜|聚會',nm) or re.search(r'協會|團契|機構|基金|事工|差會|傳道會$|互談|宣教中心|神學|書房|出版',nm)): continue
    if m: out[m[0]]['src'].append('tpe');reg_match+=1;continue
    if not inside(la,lo): continue
    c=add(n=nm,nick='',src=['tpe'],la=la,lo=lo,p='address',addr='臺北市'+r['行政區']+short_addr(r['地址']),w='',cls=classify(nm+(' 天主教' if r['教別']=='天主教' else '')))
    if c: reg_add+=1;rebuild()
print('taipei register matched',reg_match,'added',reg_add)
names=collections.defaultdict(list)
for i,c in enumerate(out): names[norm(c['n'])].append(i)
fm=0
for fn,city in (('/tmp/tp/raw/tpe_church_fa.csv','tpf'),('/tmp/tp/raw/ntpc_church.csv','ntf')):
    for r in csv.DictReader(open(fn,encoding='utf-8-sig')):
        nm=norm(r.get('名稱') or r.get('chr_name'))
        if not nm: continue
        hit=[i for i,c in enumerate(out) if sim(nm,c['n']+c.get('nick',''))>=0.8]
        if len(hit)==1: out[hit[0]]['src'].append(city);fm+=1
print('foundation registers matched',fm)
for c in out: c['src']=sorted(set(c['src']))
json.dump(out,open('/tmp/tp/churches0.json','w'),ensure_ascii=False)
print('TOTAL',len(out),collections.Counter(c['g'] for c in out).most_common())
print('left out',left.most_common())
json.dump(leftn,open('/tmp/tp/left_out.json','w'),ensure_ascii=False)
# 5 Denomination stated on the church's own website (checked 23 Dec 2026, build/webcheck.py)
WEB={'翠柏基督教會':('V','Christ’s Home (Jidu Zhi Jia) churches','基督之家'),'TheWay樂為生活廣場':('L','Lutheran churches (Taiwan Lutheran Church and others)','信義會'),
 '新北與神同行鶯桃教會':('Q','Friends (Quaker) Church in Taiwan','台灣基督教貴格會'),'泰友教會樹林依靠之家':('K','Christian and Missionary Alliance','宣道會'),'泰友教會八里泰友小組':('K','Christian and Missionary Alliance','宣道會'),
 '台北榮光小組教會':('T','New Life cell churches','新生命小組教會')}
for c in out:
    if c['n'] in WEB and c['g']=='U': c['g'],c['net'],c['netzh']=WEB[c['n']];c['gev']='web'
json.dump(out,open('/tmp/tp/churches0.json','w'),ensure_ascii=False)
print('after web',collections.Counter(c['g'] for c in out).most_common())
