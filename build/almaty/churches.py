# Almaty churches. Base = the official religious map of the Almaty city Department of Religious Affairs (religionmap.kz): every
# registered Christian place of worship ("культовое сооружение") with its address and point. Confirmed or completed with the
# Metropolitan District parish pages (mitropolia.kz), OpenStreetMap and Overture Maps.
# Rules (Kazakhstan requires registration): only registered bodies; OpenStreetMap-only points are kept only for Orthodox, Catholic,
# Armenian and Lutheran church buildings (branches of registered bodies); flat, office and administration addresses are not shown;
# non-mainstream bodies left out. Phones, e-mails and leaders' names in the sources are never kept.
import json,re,math,collections,duckdb
import geopandas as gpd,pandas as pd
from shapely.geometry import Point
from shapely.prepared import prep
W='/tmp/al/';R=W+'raw/'
exec(open(W+'build/names_r.py').read())
MERGE={'rm:3486':'rm:1817'}
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326);CITY=prep(U.union_all())
def inC(la,lo): return CITY.contains(Point(lo,la))
def norm(s): return re.sub(r'[^0-9а-яәғқңөұүһіa-z ]',' ',(s or '').lower().replace('ё','е'))
STOP=set('мро мпро местное религиозное религиозные объединение объединения храм церковь церкви собор приход приходы храма в во на имя честь иконы икона божией матери пресвятой богородицы святого святой святых святителя апостолов г алматы алма аты города город астанайской алматинской епархии епархия православной казахстана филиал рро христианская христианский христиан евангельских евангельская евангельский пресвитерианская пресвитерианский церковь протестантская баптистов центр община mro the church of римско католический католическое кафедральный кафедральный приход православный свято свято собора кафедральный'.split())
STOP|={t[:6] for t in STOP}
def toks(s): return {t[:6] for t in norm(s).replace('крестовоздвиж','воздвиж').split() if len(t)>2 and t[:6] not in STOP}
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*math.cos(math.radians(43.25)))
EXCL=re.compile(r'новоапостольск|свидетел[ейи]+ иегов|святых последних дней|мормон|церковь объединения|кришн|бахаи|христианская наука|в духе апостолов|саентолог|new apostolic|jehovah|latter',re.I)
FLAT=re.compile(r'\bкв\.?\s*\d|квартира|\bоф\.?\s*\d|офис',re.I)
ADMIN=re.compile(r'курия|диоцез|прелатур|римско-католическая епархия|митрополичий округ|епархиальное управление|кеңсесі|опус деи|opus dei',re.I)
def fam(n,den=''):
    x=(n+' '+den).lower()
    if re.search(r'адвентист',x): return 'D'
    if re.search(r'поморск|старообряд|old_believ',x): return 'B'
    if re.search(r'армян|карапет|armenian',x): return 'O'
    if re.search(r'католи|catholic',x): return 'C'
    if re.search(r'лютеран|lutheran',x): return 'L'
    if re.search(r'методист|methodist',x): return 'N'
    if re.search(r'пресвитериан|реформат|presbyter',x): return 'M'
    if re.search(r'баптист|ехб|baptist',x): return 'P'
    if re.search(r'пятидесят|ассамбле[яи] бог|веры евангельской|хве\b|полного евангелия|сун бок ым|слово жизни|pentecost',x): return 'T'
    if re.search(r'евангельск|евангелическ|протестант|библейск|evangelical|protestant',x): return 'V'
    if re.search(r'епарх|православ|приход|храм|собор|монастыр|orthodox|шіркеу',x): return 'R'
    return None
DEN={'R':('Orthodox Church of Kazakhstan (Russian Orthodox Church, Metropolitan District), Astana and Almaty Eparchy','Православная церковь Казахстана (Митрополичий округ Русской православной церкви), Астанайская и Алматинская епархия'),
 'B':('Old Believers (Old Orthodox Pomorian Church)','Старообрядцы (Древлеправославная поморская церковь)'),
 'O':('Armenian Apostolic Church','Армянская апостольская церковь'),
 'C':('Catholic Church, Diocese of the Most Holy Trinity in Almaty','Католическая церковь, епархия Пресвятой Троицы в Алматы'),
 'L':('Evangelical Lutheran Church in the Republic of Kazakhstan','Евангелическо-лютеранская церковь в Республике Казахстан'),
 'N':('Methodist church','Методистская церковь'),'M':('Presbyterian church','Пресвитерианская церковь'),
 'P':('Baptist (Evangelical Christians-Baptists)','Баптисты (евангельские христиане-баптисты)'),
 'T':('Pentecostal or charismatic church','Пятидесятническая или харизматическая церковь'),
 'V':('Evangelical church (network not stated)','Евангельская церковь (объединение не указано)'),
 'D':('Seventh-day Adventist Church','Церковь христиан адвентистов седьмого дня'),'X':('Christian church','Христианская церковь')}
def den_of(n,g):
    e,r=DEN[g]
    if g=='T' and re.search(r'ассамбле[яи] бог',n,re.I): return ('Assemblies of God (Pentecostal)','Ассамблеи Бога (пятидесятники)')
    if g=='T' and re.search(r'сун бок ым|полного евангелия',n,re.I): return ('Full Gospel church (Pentecostal)','Церковь полного Евангелия (пятидесятники)')
    if g=='T' and re.search(r'веры евангельской',n,re.I): return ('Christians of Evangelical Faith (Pentecostal)','Христиане веры евангельской (пятидесятники)')
    if g=='P' and re.search(r'голгоф',n,re.I): return ('Baptist (Evangelical Christians-Baptists), Calvary churches','Баптисты (евангельские христиане-баптисты), церкви «Голгофа»')
    if g=='M' and re.search(r'реформат',n,re.I): return ('Reformed Presbyterian church','Реформатская пресвитерианская церковь')
    if g=='R' and re.search(r'монастыр',n,re.I): return (e+', monastery',r+', монастырь')
    return (e,r)
def clean_name(n):
    n=re.sub(r'^\s*(МПРО|МРО|МРЦХП|[Мм]естное [Рр]елигиозн\w* [Оо]бъединени\w*|[Рр]елигиозное [Оо]бъединение|Филиал РРО Астанайской и Алматинской епархии Православной Церкви Казахстана|Филиал местного православного религиозного объединения)\s*','',n)
    n=re.sub(r'(?:\s+в)?\s+(г\.|города)\s*(Алматы|АЛМАТЫ|Алма-Аты)\b\.?','',n);n=re.sub(r'\s*Астанайской и Алматинской [Ее]парх\w*\s*','',n)
    n=n.strip(' ."«»“”').replace('»»','»');n=re.sub(r'\s+',' ',n)
    if n.count('«')>n.count('»'): n+='»'
    if n.count('»')>n.count('«'): n=n.replace('»','',n.count('»')-n.count('«'))
    return n
TLR=dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюяәғқңөұүһі',['a','b','v','g','d','e','yo','zh','z','i','y','k','l','m','n','o','p','r','s','t','u','f','kh','ts','ch','sh','shch','','y','','e','yu','ya','a','g','k','n','o','u','u','h','i']))
def trl(w): return ''.join((TLR[ch.lower()].capitalize() if ch.isupper() else TLR[ch.lower()]) if ch.lower() in TLR else ch for ch in w)
QEN={'Надежда':'Hope','Мир Евангелия':'World of the Gospel','Откровение':'Revelation','Сион':'Zion','Эдем':'Eden','Путь':'The Way','Альфа и Омега':'Alpha and Omega','Новая жизнь':'New Life','Источник жизни':'Source of Life','Хлеб Жизни':'Bread of Life','Река жизни':'River of Life','Свет Иисуса':'Light of Jesus','Утешение':'Comfort','Путь спасения':'Way of Salvation','Гефсимания':'Gethsemane','Вифания':'Bethany','Вифлеем':'Bethlehem','Манна Небесная':'Manna from Heaven','Радость':'Joy','Живой камень':'Living Stone','ЖИВОЙ КАМЕНЬ':'Living Stone','Рост':'Growth','Завет':'Covenant','Добрые плоды':'Good Fruit','Источник живой воды':'Spring of Living Water','Утренняя звезда':'Morning Star','Чистая Волна':'Pure Wave','Всенародная':'All Nations','Голгофа':'Calvary','Эммануил':'Emmanuel','Салем':'Salem','Агапе':'Agape','Вышний Салим':'Salem on High','Храм Искупления Христом Спасителем':'Redemption by Christ the Saviour','Свет на востоке':'Light in the East','Свет Миру':'Light to the World','Царство Божие':'Kingdom of God','Еркин':'Erkin','Үміт':'Umit (Hope)','Ракым':'Rakym (Mercy)','Жарық Нұр':'Zharyk Nur (Bright Light)','Мухаббат':'Mukhabbat (Love)','Сун Бок Ым':'Sun Bok Eum (Full Gospel)','К.М, Сун Бок Ым':'Sun Bok Eum (Full Gospel), Akbulak','ГУД НЬЮС':'Good News','Корё':'Koryo','Квинс':'Queens','Алмагуль':'Almagul','ОНСЕЗАН':'Onsezan','Иктус':'Ichthys','Авен -Езер':'Ebenezer','Дэсин':'Daeshin','Наукан':'Naukan','Шанырак':'Shanyrak','Нижат':'Nizhat','Сонсо':'Sonso','Ата':'Ata','Дунамис':'Dunamis'}
TEN={'M':'Presbyterian Church','P':'Baptist Church','T':'Pentecostal Church','V':'Evangelical Church','N':'Methodist Church','D':'Seventh-day Adventist Church','L':'Lutheran Church','C':'Catholic parish','R':'Orthodox church','B':'Old Believer community','O':'Armenian church'}
def en_of(c):
    n=c['n'];q=re.findall(r'[«"“]([^»"”]+)',n)
    if c['g']=='T' and re.search(r'ассамбле[яи] бог',n,re.I):
        q2=re.split(r'\s*[–-]\s*',q[-1] if q else n)[-1].strip(' »') if (q and re.search(r'[–-]',q[-1])) or not q else q[-1]
        return 'Assembly of God “'+QEN.get(q2,trl(q2))+'”'
    if c['g']=='D': return 'Seventh-day Adventist Church ('+('Omskaya Street' if 'Омская' in c['a'] else 'Kairbekov Street' if 'айрбеков' in c['a'].lower() or 'аирбеков' in c['a'].lower() else trl(c['a'][:20]))+')'
    if re.search(r'Церковь Воскресенья Христова',n): return 'Church of the Resurrection of Christ'
    t=TEN[c['g']]
    if re.search(r'центр',n,re.I) and not re.search(r'церк',n,re.I): t=t.replace('Church','Centre')
    if re.search(r'реформат',n,re.I): t='Reformed Presbyterian Community'
    if re.search(r'миссия',n,re.I): t='Baptist Mission'
    if q:
        k=q[-1].strip();return t+' “'+QEN.get(k,trl(k))+'”'
    if re.search(r'центральная церковь евангельских',n,re.I): return 'Almaty Central Baptist Church'
    if c['g']=='N' and re.search(r'Алматинская',n): return 'Almaty Methodist Church'
    if 'Первая пресвитериан' in n: return 'First Presbyterian Church'
    if 'Свет Миру' in n: return 'Evangelical Bible Church “Light to the World”'
    if c['g']=='P' and 'Голгофа' in n: return 'Calvary Baptist Centre'
    if c['g']=='P': return 'Baptist Church (Kalkaman-2)' if 'Калкаман' in c['a'] else t
    return t
def clean_addr(a):
    a=re.sub(r'^\s*(г\s*\.?\s*|город\s*)?(Алматы|АЛМАТЫ)\s*,?\s*','',a.strip(),flags=re.I);a=re.sub(r'\s+',' ',a).strip(' ,.')
    return a
out=[];excl=[];nog=[]
# 1. official register
rmo=json.load(open(R+'rm_objects.json'))
GEO={'2092':(43.3267247,76.9683651),'2094':(43.3094315,76.9379529)}
for o in rmo:
    if not o['la'] and o['id'] in GEO: o['la'],o['lo']=GEO[o['id']];o['geo']='nominatim'
for o in rmo:
    n=o['n']
    if o['newrel'] or o['conf']!='Христианство' or EXCL.search(n): excl.append((clean_name(n),'not mainstream (New Apostolic, Latter-day Saints, Jehovah’s Witnesses, Unification, Oneness)' if o['conf']=='Христианство' or 'Иегов' in n else 'not Christian (“new religions” list)','register'));continue
    if ADMIN.search(n): nog.append((clean_name(n),'administration office, not a congregation'));continue
    if FLAT.search(o['a']): nog.append((clean_name(n),'flat or office address: registered, but not shown'));continue
    if not o['la'] or not inC(o['la'],o['lo']): nog.append((clean_name(n),'no point in the register and the address could not be placed' if not o['la'] else 'point outside the city'));continue
    g=fam(n) or 'X'
    att=re.sub(r'\s*Филиалы.*$','',o['reg_att'] or '').strip()
    att=re.sub(r'\s*(человек|чел\.?)\s*$','',att).strip()
    if not re.search(r'\d',att) or len(att)>20: att=''
    out.append(dict(src='rm',n=clean_name(n),n_reg=n,la=o['la'],lo=o['lo'],g=g,geo=o.get('geo','register'),a=clean_addr(o['a']),w='',ids=['rm:'+o['id']],reg=o['reg'],att=att,url='https://religionmap.kz/ru/object/'+o['id']))
# de-duplicate re-registrations (same body, nearby)
ded=[]
for c in out:
    if c['ids'][0] in MERGE:
        t=[m for m in ded if MERGE[c['ids'][0]] in m['ids']]
        if t: t[0]['ids']+=c['ids'];continue
    q=lambda x:(re.findall(r'[«"“]([^»"”]+)',x) or [''])[0].lower().strip()
    d=[m for m in ded if dist((c['la'],c['lo']),(m['la'],m['lo']))<150 and ((q(c['n']) and q(c['n'])==q(m['n'])) or (not q(c['n']) and not q(m['n']) and (toks(c['n'])<=toks(m['n']) or toks(m['n'])<=toks(c['n']))))]
    if d: d[0]['ids']+=c['ids'];d[0]['att']=d[0]['att'] or c['att'];continue
    ded.append(c)
out=ded
print('register kept',len(out),'not shown',len(nog),'excluded',len(excl))
for c in out: c['srcs']={'rm'}
# 2. Metropolitan District parish pages
MIT=json.load(open(R+'mit.json'))
def street(a): 
    m=re.search(r'(?:ул\.?|улица|пр\.?|проспект)\s*([А-ЯЁа-яё]+)[^,\d]*,?\s*(?:д\.)?\s*(\d+)',a or '');return (m.group(1)[:6].lower(),m.group(2)) if m else None
nm=0;mit_un=[]
for m in MIT:
    if re.search(r'область|Кунаев|часовня',m['a']+' '+m['n'],re.I): continue
    st=street(m['a']);best=None
    for c in out:
        if c['g']!='R': continue
        if (st and street(c['a'])==st) or (toks(m['n'].split(',')[0])&toks(c['n_reg'])):
            best=c;break
    if best: best['srcs'].add('mit');best['w']=best['w'] or m['url'];best['n_mit']=m['n'].split(', город')[0].split(', поселок')[0];nm+=1
    else: mit_un.append(m)
print('mitropolia matched',nm,'unmatched',[(m['n'][:50],m['a'][:50]) for m in mit_un])
# 3. OpenStreetMap
osm=[e for e in json.load(open(R+'osm_q1.json'))['elements'] if e['tags'].get('amenity')=='place_of_worship' and e['tags'].get('religion') in ('christian',None)]
added=[]
for e in osm:
    t=e['tags'];la=e.get('lat',e.get('center',{}).get('lat'));lo=e.get('lon',e.get('center',{}).get('lon'))
    if not inC(la,lo): continue
    n=t.get('name:ru') or t.get('name') or '';den=t.get('denomination','')
    if EXCL.search(n) or den in ('jehovahs_witness','new_apostolic','mormon'): excl.append((n,'not mainstream','osm'));continue
    if ADMIN.search(n) or FLAT.search(t.get('addr:housenumber','')) or re.search(r'comunione|движение',n,re.I): continue
    g=fam(n,den if den!='pagans' else '')
    best=None;bd=1e9
    for c in out:
        d=dist((la,lo),(c['la'],c['lo']));nt=toks(n)&(toks(c['n_reg'])|toks(c.get('n_mit','')))
        ok=(d<120 and (g in (None,c['g']) or nt)) or (d<5000 and nt and g in (None,c['g']) and c.get('bld')!='osm')
        if ok and d<bd: best,bd=c,d
    w=t.get('website') or t.get('contact:website') or ''
    if re.search(r'vk\.com|instagram|facebook|gmail|mail\.ru',w): w=''
    if best:
        best['srcs'].add('osm');best['ids'].append('osm:%s%s'%(e['type'][0],e['id']));best['w']=best['w'] or w
        if not best.get('en') and t.get('name:en'): best['en']=t['name:en']
        best['osm_n']=n;best['bld']='osm';best['moved']=round(bd)
        if bd>40: print('  register point moved to OpenStreetMap building',round(bd),'m:',best['n'][:60],'<-',n[:50])
        best['la'],best['lo']=la,lo
        continue
    if g in ('R','C','O','L') and n and n not in ('Православная церковь',) and not re.search(r'часовн|подземн|семинари|скит|пустынь|движение|comunione',n,re.I):
        added.append(dict(src='osm',n=n,la=la,lo=lo,g=g,a=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),w=w,ids=['osm:%s%s'%(e['type'][0],e['id'])],srcs={'osm'},bld='osm',en=t.get('name:en','')))
    else: nog.append((n or '(no name)','OpenStreetMap only, not on the official register: not shown'))
# OSM-only Orthodox points named by the Metropolitan District
for c in added:
    for m in mit_un:
        if toks(m['n'].split(',')[0])&toks(c['n']): c['srcs'].add('mit');c['w']=c['w'] or m['url'];c['n_mit']=m['n'].split(', город')[0]
out+=added
print('osm-only added',[(c['n'],c['g']) for c in added])
# 4. Overture Maps places: confirmation and website only
for name,web,la,lo,cat in duckdb.sql(f"select name,websites,la,lo,cat from '{R}ov.parquet' where cat in ('christian_place_of_worship','roman_catholic_place_of_worship','religious_organization')").fetchall():
    best=None;bd=1e9
    for c in out:
        d=dist((la,lo),(c['la'],c['lo']))
        if d<80 and d<bd: best,bd=c,d
    if best:
        best['srcs'].add('ov')
        if web and not best['w'] and not re.search(r'churchofjesuschrist|vk\.com|instagram|facebook',web[0]): best['w']=web[0]
for c in out:
    c['den'],c['den_ru']=den_of(c.get('n_reg') or c['n'],c['g'])
    if c['g']=='X': c['g']='V';c['den'],c['den_ru']=DEN['V']
    if c['ids'][0] in NM: c['n'],c['en']=NM[c['ids'][0]]
    else: c['en']=en_of(c)
json.dump(dict(cong=[dict(c,srcs=sorted(c['srcs'])) for c in out],excl=excl,nog=nog,mit_un=mit_un),open(W+'churches1.json','w'),ensure_ascii=False,indent=0)
print('total',len(out),collections.Counter(c['g'] for c in out),collections.Counter(len(c['srcs'])>=2 for c in out))
print(collections.Counter(x[1] for x in nog))
