# Moscow churches: merge the Moscow City Diocese parish map (moseparh.ru), OpenStreetMap, Wikidata and church-body
# directories (Russian Union of Evangelical Christians-Baptists, Catholic Archdiocese, Moscow Adventist Conference);
# classify family; leave out non-mainstream groups, chapels/shrines, institutional chapels and anything at a flat address.
import json,re,math,collections,glob,html,sys,os
import geopandas as gpd
from shapely.geometry import Point
from shapely.prepared import prep
sys.path.insert(0,'/tmp/mo/build');from geo import geocode
W='/tmp/mo/';R=W+'raw/'
import pandas as pd;U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326);MO=prep(U.union_all())
def inM(la,lo): return MO.contains(Point(lo,la))
def norm(s): return re.sub(r'[^0-9а-яa-z ]',' ',(s or '').lower().replace('ё','е'))
STOP=set('храм церковь собор часовня кафедральный кафедральная домовая домовый домовой во в на при у имя честь иконы икона божией божия матери пресвятой богородицы святого святой святых святителя святителей мученика мученицы великомученика великомученицы преподобного преподобной благоверного блаженной апостола апостолов пророка равноапостольных равноапостольного праведного господня господа живоначальной г москва москве подворье патриаршее приход церкви'.split())
def toks(s): return {t[:6] for t in norm(s).split() if len(t)>2 and t not in STOP}
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*math.cos(math.radians(55.75)))
EXCL_DEN={'jehovahs_witness','new_apostolic','mormon','latter_day_saints','christian_science','unification','unitarian','spiritist','church_of_christ_scientist'}
EXCL_NAME=re.compile(r'новоапостольск|свидетел[ейи]+ иегов|зал царства|святых последних дней|цихспд|мормон|богородичн(ый|ого) центр|последнего завета|церковь объединения|христианская наука|церковь бога|саентолог|совета? церквей евангельских христиан-баптистов|международного совета церквей',re.I)
# families
def fam(den,name,extra=''):
    d=(den or '').lower();n=norm(name)+' '+norm(extra)
    if 'adventist' in d or 'адвентист' in n: return 'D'
    if 'old_believers' in d or re.search(r'старообряд|древлеправослав|белокриниц|поморск|единоверч',n): return 'B'
    if d in('armenian_apostolic','assyrian','serbian_orthodox','coptic','georgian_orthodox','bulgarian_orthodox','antiochian_orthodox','greek_orthodox','syriac_orthodox') or re.search(r'армянск|ассирийск|сербск|болгарск|антиохийск|коптск|грузинская православн|мат марьям|сурб',n): return 'O'
    if d in('catholic','roman_catholic','latin') or re.search(r'католи|костел|костёл|св\.? людовика|непорочного зачатия',n): return 'C'
    if 'anglican' in d or 'англикан' in n: return 'A'
    if 'lutheran' in d or 'лютеран' in n or 'evangelical_lutheran' in d: return 'L'
    if 'baptist' in d or re.search(r'баптист|ехб\b|е х б',n): return 'P'
    if d in('pentecostal','charismatic') or re.search(r'пятидесят|хве\b|христиан веры евангельской|слово жизни|духа святого|харизмат',n): return 'T'
    if d in('evangelical','protestant','presbyterian','methodist','reformed') or re.search(r'евангельск|пресвитериан|методист|протестант|onnuri',n): return 'V'
    if 'orthodox' in d or re.search(r'православ|храм|собор|церковь .*(николая|покрова|успения|воскресения|троицы|рождества)',n): return 'R'
    return None
out=[]
# ---------- 1. Moscow City Diocese map
F=json.load(open(R+'mp_data.json'))['result']['features']
def mpinfo(i):
    p=R+'mpi/%s.html'%i
    if not os.path.exists(p): return {}
    t=re.sub(r'<[^>]+>','|',open(p).read());t=re.sub(r'\s*\|\s*','|',t);t=re.sub(r'\|+','|',html.unescape(t))
    g=lambda k:(re.search(k+r':\|([^|]*)',t) or [None,''])[1].strip()
    name=t.strip('|').split('|')[0]
    return dict(name=name,aff=g('Принадлежность'),addr=g('Адрес'),web=g('Сайт'),status=g('Статус'),parent=g('Относится к'))
nmp=0;mp_inactive=[]
for x in F:
    p=x['properties']
    if p['type'] not in ('3','42','19'): continue
    la,lo=x['geometry']['coordinates']
    if not inM(la,lo): continue
    I=mpinfo(p['infoId']);n=(I.get('name') or p['hintContent'] or '').strip()
    if I.get('status')=='не действующий': mp_inactive.append(n);continue
    aff=I.get('aff','');vic=[a.strip() for a in aff.split(',')[2:]]
    web=I.get('web','')
    if web and not web.startswith('http'): web='http://'+web
    out.append(dict(src='mp',n=re.sub(r'\s+',' ',n),la=la,lo=lo,g='R',den='Russian Orthodox Church – '+(', '.join(vic) if vic else 'Moscow City Diocese'),den_ru='Русская Православная Церковь – '+(', '.join(vic) if vic else 'Московская (городская) епархия'),
        w=web,a=I.get('addr',''),ids=['mp:'+p['infoId']],podv=p['type'] in ('42','19')));nmp+=1
# ---------- 2. OSM
excl=[];
for k,i,la,lo,t in json.load(open(W+'osm_pow.json')):
    if not inM(la,lo): continue
    n=t.get('name') or t.get('name:ru') or '';den=t.get('denomination','')
    if den in EXCL_DEN or EXCL_NAME.search(n+' '+t.get('operator','')): excl.append((n,den or 'name','osm'));continue
    if t.get('disused') or t.get('abandoned') or 'disused:amenity' in t or t.get('building')=='construction' or t.get('construction'): excl.append((n,'disused or under construction','osm-skip'));continue
    out.append(dict(src='osm',n=n,la=la,lo=lo,g=fam(den,n,t.get('operator','')),w=t.get('website') or t.get('contact:website') or '',den=den,ids=['osm:%s%s'%(k,i)],
        a=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),wd=t.get('wikidata',''),bld=t.get('building',''),en=t.get('name:en','')))
# ---------- 3. Wikidata
WD={}
for b in json.load(open(R+'wd.json'))['results']['bindings']:
    q=b['i']['value'].rsplit('/',1)[1];c=re.findall(r'[-\d.]+',b['c']['value']);lo,la=float(c[0]),float(c[1])
    e=WD.setdefault(q,dict(q=q,n=b.get('iLabel',{}).get('value',''),en=b.get('en',{}).get('value',''),la=la,lo=lo,rel=set(),inst=set(),dis=False))
    if 'relLabel' in b: e['rel'].add(b['relLabel']['value'])
    e['inst'].add(b.get('instLabel',{}).get('value',''))
    if 'dis' in b: e['dis']=True
BADI=re.compile(r'мечеть|синагога|буддийск|бывшее|разрушенн|руины|дом причта|трапезная|destroyed|колокольня|монастырь|temple complex|часовня|капелла',re.I)
WDL=[e for e in WD.values() if inM(e['la'],e['lo']) and not e['dis'] and not all(BADI.search(i) for i in e['inst']) and not re.search(r'мечеть|синагог|ислам|иудаизм|буддизм',' '.join(e['rel'])+' '.join(e['inst']))]
# ---------- 4. directories
dirs=[];nog=[]
for e in json.load(open(R+'ruecb_moscow.json')):
    if not re.search(r'москв',e['a'],re.I) or re.search(r'область|обл\.',e['a']): continue
    if re.search(r'кв\.\s*\d',e['a']): nog.append((e['n'],'flat address: not shown'));continue
    nm=re.sub(r'\s*\(.*$','',e['n']).strip()
    dirs.append(dict(src='bap',n=nm,la=e['la'],lo=e['lo'],g='P',w=e['w'],den='Russian Union of Evangelical Christians-Baptists',den_ru='Российский союз евангельских христиан-баптистов',ids=['bap:'+nm],a=re.sub(r'\s*,?\s*$','',e['a']),dirn='RUECB'))
CATH=[('Кафедральный собор Непорочного Зачатия Пресвятой Девы Марии','Москва, ул. Малая Грузинская, 27/13','Cathedral of the Immaculate Conception','https://cathmos.ru/'),
      ('Храм святого Людовика','Москва, ул. Малая Лубянка, 12','Church of St Louis','https://cathmos.ru/org/moskva-prihod-svyatogo-lyudovika/'),
      ('Приход святой Ольги','Москва, проезд Кирова, 6','Parish of St Olga','https://cathmos.ru/org/moskva-prihod-svyatoj-olgi/')]
for n,a,en,w in CATH:
    ll,how=geocode(a)
    if ll: dirs.append(dict(src='cat',n=n,la=ll[0],lo=ll[1],g='C',w=w,den='Catholic Archdiocese of the Mother of God at Moscow',den_ru='Архиепархия Божией Матери в Москве',ids=['cat:'+en],a=a.replace('Москва, ',''),dirn='Archdiocese'))
    else: nog.append((n,'not geocoded'))
sda=collections.OrderedDict()
for e in json.load(open(R+'sda_moscow.json')): sda.setdefault(e['a'],[]).append(e['n'])
for a,ns in sda.items():
    if 'Старосадский' in a: nog.append((a,'meets in the Lutheran Cathedral, already on the map'));continue
    ll,how=geocode(a.replace('Наметника','Наметкина'))
    if not ll: nog.append((a,'not geocoded'));continue
    n='Церковь адвентистов седьмого дня'+(' – община «%s»'%ns[0] if len(ns)==1 else ' – общины '+', '.join('«%s»'%x for x in ns))
    dirs.append(dict(src='sda',n=n,la=ll[0],lo=ll[1],g='D',w='https://mosadvent.ru/',den='Seventh-day Adventist Church – Moscow Conference',den_ru='Церковь христиан адвентистов седьмого дня – Московское объединение',ids=['sda:'+a],a=a.replace('Москва, ',''),dirn='Adventist'))
print('diocese',nmp,'inactive',len(mp_inactive),'osm',sum(1 for c in out if c['src']=='osm'),'wd',len(WDL),'dirs',len(dirs),'not used',nog)
# ---------- merge
def similar(a,b): return bool(toks(a['n'])&toks(b['n']))
merged=[]
for c in sorted(out,key=lambda c:{'osm':0,'mp':1}[c['src']]):
    best=None;bd=1e9
    for m in merged:
        d=dist((c['la'],c['lo']),(m['la'],m['lo']))
        if d>250: continue
        if c['src']=='mp' and 'mp' in m['srcs']: continue
        ok=(d<30 and (similar(c,m) or not c['n'] or not m['n'] or c['src']!=m['src'])) or (d<250 and similar(c,m) and c['src']!=list(m['srcs'])[0])
        if ok and d<bd: best,bd=m,d
    if best:
        best['srcs'].add(c['src']);best['ids']+=c['ids']
        for k in('w','a','wd','den_ru','en'):
            if not best.get(k) and c.get(k): best[k]=c[k]
        if c['src']=='mp':
            best['n_mp']=c['n'];best['den']=c['den'];best['den_ru']=c['den_ru'];best['g']='R';best['podv']=c['podv']
            best['a']=c['a'] or best.get('a','')
        if not best['n'] and c['n']: best['n']=c['n']
        if not best['g']: best['g']=c['g']
    else:
        c=dict(c);c['srcs']={c['src']};merged.append(c)
wdadd=0
for e in WDL:
    best=None;bd=1e9
    for m in merged:
        d=dist((e['la'],e['lo']),(m['la'],m['lo']))
        if (m.get('wd')==e['q']) or ((d<40 or (d<200 and toks(e['n'])&toks(m['n']))) and d<bd): best,bd=m,(0 if m.get('wd')==e['q'] else d)
    rel=' '.join(e['rel'])
    if best:
        best['srcs'].add('wd');best['wd']=best.get('wd') or e['q'];best['rel']=rel
        if not best.get('en') and e['en']: best['en']=e['en']
        if not best['g']: best['g']=fam('',e['n'],rel+' '+' '.join(e['inst']))
    elif re.search(r'храм|церковь|собор|church|cathedral',e['n'],re.I) and not EXCL_NAME.search(e['n']) and (e['rel'] or any(re.search(r'храм|собор|церковь',i) for i in e['inst'])):
        merged.append(dict(src='wd',n=e['n'],la=e['la'],lo=e['lo'],g=fam('',e['n'],rel+' '+' '.join(e['inst'])),w='',den='',ids=['wd:'+e['q']],srcs={'wd'},wd=e['q'],rel=rel,en=e['en'],inst=sorted(e['inst'])));wdadd+=1
dadd=0
for c in dirs:
    best=None;bd=1e9
    for m in merged:
        d=dist((c['la'],c['lo']),(m['la'],m['lo']))
        if ((d<120 and (similar(c,m) or m['g'] in (None,'X',c['g'],'V'))) or (d<600 and similar(c,m) and m['g']==c['g'])) and m['g'] not in ('R','B') and d<bd: best,bd=m,d
    if best and not (best['srcs']&{'bap','cat','sda'}):
        best['srcs'].add(c['src']);best['g']=c['g'];best['dirn']=c['dirn'];best['den']=c['den'];best['den_ru']=c['den_ru'];best['n_dir']=c['n']
        for k in('w','a'):
            if not best.get(k): best[k]=c[k]
    else:
        c=dict(c);c['srcs']={c['src']};merged.append(c);dadd+=1
print('merged',len(merged),'wd added',wdadd,'dir added',dadd,'excluded',len(excl),collections.Counter(x[1] for x in excl))
json.dump(dict(cong=[dict(m,srcs=sorted(m['srcs'])) for m in merged],excl=excl,nog=nog,mp_inactive=mp_inactive),open(W+'churches0.json','w'),ensure_ascii=False,indent=0)
print(collections.Counter(m['g'] for m in merged))
print(collections.Counter(tuple(sorted(m['srcs'])) for m in merged))
