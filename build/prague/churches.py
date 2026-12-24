# Prague churches: merge OpenStreetMap, the Archdiocese of Prague catalogue (katalog.apha.cz, churches with regular services), Wikidata,
# church-body lists (Evangelical Church of Czech Brethren via Evangnet, Baptist Union, Seventh-day Adventists, Old Catholic Church, Anglican)
# and checked Overture Maps place listings for congregations in rented rooms; classify family; leave out non-mainstream groups and chapels.
import json,re,math,collections,sys
import geopandas as gpd,pandas as pd
from shapely.geometry import Point
from shapely.prepared import prep
sys.path.insert(0,'/tmp/pr/build');from geo import geocode,fold
W='/tmp/pr/';R=W+'raw/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326);MO=prep(U.union_all())
import json as _j
KU={m['n']:m for m in _j.load(open(R+'vfr_units.json'))['KatastralniUzemi']}
from shapely.geometry import shape
KUG={k:prep(shape(v['geom']).buffer(0.004)) for k,v in KU.items()}
def inP(la,lo): return MO.contains(Point(lo,la))
def norm(s): return re.sub(r'[^0-9a-z ]',' ',fold(s or ''))
STOP=set('kostel kostela chram chramu kaple kaplicka farni filialni klasterni katedrala bazilika svaty svata svate svateho svatych sv praha nanebevzeti panny marie p m pm blahoslavene matky bozi boziho pana jezise krista a u v na pod nad pri do prazska prazske ii iii rotunda church of saint st the in'.split())
def toks(s): return {t[:5] for t in norm(s).split() if len(t)>2 and t not in STOP}
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*0.6428)
EXCL_DEN={'jehovahs_witness','mormon','latter_day_saints','christian_science','unification','unitarian','spiritist','new_apostolic','bible_students','christian_community','jewish'}
EXCL_NAME=re.compile(r'svědk|svedk|jehov|království|kralovstvi|svatých posledních|posledních dnů|mormon|kůlové|unitář|unitari|obec křesťanů|rosicruc|scientolog|kingdom hall',re.I)
def fam(den,name,extra=''):
    d=(den or '').lower();n=norm(name)+' '+norm(extra)
    if 'adventist' in d or 'adventist' in n: return 'D'
    if 'hussite' in d or re.search(r'husitsk|husuv sbor|ccsh|farskeho',n): return 'H'
    if d in('old_catholic',) or 'starokatol' in n: return 'K'
    if d in('orthodox','russian_orthodox','greek_orthodox','romanian_orthodox','serbian_orthodox','georgian_orthodox','armenian_apostolic','coptic_orthodox','bulgarian_orthodox') or re.search(r'pravoslav',n): return 'O'
    if d in('catholic','roman_catholic','greek_catholic') or re.search(r'rimskokatol|reckokatol|farnost',n): return 'C'
    if d in('czech_brethren',) or re.search(r'ceskobratrsk|\bcce\b|evangnet',n): return 'E'
    if 'lutheran' in d or re.search(r'augsbursk|luter',n): return 'E'
    if re.search(r'cirkev bratrsk|cirkve bratrsk|\bcb\b',n): return 'B'
    if 'baptist' in d or 'baptist' in n or re.search(r'\bbjb\b',n): return 'P'
    if d in('pentecostal','charismatic') or re.search(r'apostolsk|letnic|krestanske spolecenstvi|slovo zivota',n): return 'T'
    if 'methodist' in d or 'metodist' in n: return 'V'
    if 'anglican' in d or 'anglik' in n: return 'A'
    if d in('evangelical','protestant','reformed','presbyterian','free_church') or re.search(r'evangel|protestant|modliteb',n): return 'V'
    return None
out=[]
# ---------- 1. OSM
excl=[];
for k,i,la,lo,t in json.load(open(W+'osm_pow.json')):
    if not inP(la,lo): continue
    n=t.get('name') or '';den=t.get('denomination','')
    if den in EXCL_DEN or EXCL_NAME.search(n+' '+t.get('operator','')): excl.append((n,den or 'name','osm'));continue
    if t.get('disused') or t.get('abandoned') or 'disused:amenity' in t or t.get('building')=='construction': excl.append((n,'disused','osm-skip'));continue
    out.append(dict(src='osm',n=n,la=la,lo=lo,g=fam(den,n,t.get('operator','')),w=t.get('website') or t.get('contact:website') or '',den=den,ids=['osm:%s%s'%(k,i)],
        a=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),wd=t.get('wikidata',''),bld=t.get('building',''),en=t.get('name:en',''),osmname=n))
# ---------- 2. Wikidata (candidates for placing catalogue churches, confirmation)
WD={}
for b in json.load(open(R+'wd.json'))['results']['bindings']:
    q=b['i']['value'].rsplit('/',1)[1];c=re.findall(r'[-\d.]+',b['c']['value']);lo,la=float(c[0]),float(c[1])
    e=WD.setdefault(q,dict(q=q,n=b.get('iLabel',{}).get('value',''),en=b.get('en',{}).get('value',''),la=la,lo=lo,rel=set(),inst=set(),dis=False))
    if 'relLabel' in b: e['rel'].add(b['relLabel']['value'])
    e['inst'].add(b.get('instLabel',{}).get('value',''))
    if 'dis' in b: e['dis']=True
BADI={'zaniklý kostel','výklenková kaple','zastavení křížové cesty','zaniklá entita','zaniklá stavba','márnice','boží muka','socha','zvonička','zřícenina kostela','budova divadla','kolumbárium'}
WDL=[e for e in WD.values() if inP(e['la'],e['lo']) and not e['dis'] and not (e['inst']&BADI) and not re.match(r'Q\d+$',e['n'])]
# ---------- 3. Archdiocese of Prague catalogue
P=json.load(open(R+'apha_parishes.json'));nog=[];apha=[];adrop=[]
KIND=re.compile(r'^(farní |filiální |klášterní |kapitulní |vojenský |poutní |hřbitovní |bývalý |špitální |zámecký |konventní |rektorátní |děkanský |proboštský )?(kostel|katedrála|bazilika|chrám|rotunda|kaple|konkatedrála)',re.I)
for p in P:
    for c in p['ch']:
        m=KIND.match(c['n']);kind=(m.group(2).lower() if m else '')
        if c['reg'] is False: adrop.append((c['n'],'no regular services (catalogue)'));continue
        if c['reg'] is None and kind in ('kaple','') : adrop.append((c['n'],'chapel, services not stated'));continue
        if re.match(r'hřbitovní',c['n'],re.I) and not c['reg']: adrop.append((c['n'],'cemetery church, services not stated'));continue
        loc=c['n'].rsplit(',',1)[1].strip() if ',' in c['n'] else ''
        loc=re.sub(r'^Praha[- ]','',loc).strip();loc={'Hrad':'Hradčany'}.get(loc,loc)
        apha.append(dict(n=c['n'],a=c['a'],reg=c['reg'],loc=loc,par=p['n'],pw=p['w']))
print('catalogue churches kept',len(apha),'dropped',len(adrop),collections.Counter(x[1] for x in adrop))
cands=[('osm',i,o) for i,o in enumerate(out) if o['g'] in ('C',None)]+[('wd',i,e) for i,e in enumerate(WDL) if not (e['rel']-{'katolicismus','Řeckokatolická církev'}) ]
def place(a):
    t=toks(re.sub(r',.*$','',a['n']));best=None;bs=0
    area=KUG.get(a['loc'])
    for s,i,o in cands:
        if area and not area.contains(Point(o['lo'],o['la'])): continue
        if not area:
            ll,_=geocode(a['a'])
            if not ll or dist(ll,(o['la'],o['lo']))>700: continue
        ot=toks(o['n'])
        sc=len(t&ot)/max(1,len(t)) if t else 0
        if sc>bs or (sc==bs and best and s=='osm' and best[0]=='wd'): best,bs=(s,i,o),sc
    return best if bs>=0.5 else None
nplace=collections.Counter()
for a in apha:
    b=place(a)
    if b:
        s,i,o=b;a['la'],a['lo']=o['la'],o['lo'];a['how']=s;a['hit']=(s,i)
    else:
        ll,how=geocode(a['a'])
        if not ll or not inP(*ll): nog.append((a['n'],'not placed: '+a['a']));a['la']=None;continue
        a['la'],a['lo']=ll;a['how']=how;a['hit']=None
    nplace[a['how']]+=1
print('catalogue placement',nplace,'not placed',len(nog))
# ---------- 4. church-body lists
BODY={'cce':('E','Evangelical Church of Czech Brethren (ČCE)','Českobratrská církev evangelická (ČCE)','Evangnet list of ČCE congregations'),
 'bjb':('P','Baptist Union in the Czech Republic (BJB)','Bratrská jednota baptistů (BJB)','Baptist Union list'),
 'sda':('D','Seventh-day Adventist Church','Církev adventistů sedmého dne','Adventist list'),
 'sk':('K','Old Catholic Church in the Czech Republic','Starokatolická církev v ČR','Old Catholic Church list'),
 'ang':('A','Anglican-Episcopal (Church of England Diocese in Europe, with the Episcopal Church)','Anglikánská a episkopální církev','Anglican chaplaincy')}
dirs=[]
for src,n,a,w,ll in json.load(open(R+'dirs.json')):
    g,den,dencs,dn=BODY[src]
    if ll: how='list'
    else:
        ll,how=geocode(a)
    if not ll or not inP(*ll): nog.append((n,'not geocoded: '+a));continue
    dirs.append(dict(src=src,n=n,la=ll[0],lo=ll[1],g=g,w=w,den=den,den_cs=dencs,ids=[src+':'+n],a=a,dirn=dn))
# ---------- 5. Overture Maps listings checked by hand (name in Overture -> family, denomination, Czech denomination)
B=('B','Church of Brethren (Církev bratrská)','Církev bratrská')
KS=('T','Christian Fellowship Prague (Křesťanské společenství, Pentecostal-charismatic)','Křesťanské společenství Praha (letniční a charismatické)')
HU=('H','Czechoslovak Hussite Church','Církev československá husitská')
ECM=('V','Evangelical Methodist Church (United Methodist)','Evangelická církev metodistická')
RCCG=('T','Redeemed Christian Church of God (Pentecostal, Nigerian)','Redeemed Christian Church of God (letniční, nigerijská)')
OVR={'CB Dejvice':B,'CB Skalka':B,'Církev Bratrská Černý Most Chvaly':B,'Církev bratrská Praha Vinohrady':B,'CB Bohnice':B,'CB Ládví':B,'CB Praha 1 - Soukenická':B,'CB Rajská Zahrada':B,
 'Církev Bratrská':B,'Církev bratrská Praha 13':B,'Sbor Církve bratrské Praha 4 - Šeberov':B,'Sbor Církve bratrské na Smíchově':B,'Sbor Církve bratrské v Praze 9':B,
 'KS Hostivař':KS,'KS Praha Jih':KS,'KS Prosek':KS,'Křesťanské Společenství Praha':KS,'Křesťanské společenství Praha Sever':KS,'Křesťanské společenství Praha Střed':KS,'Přístav':KS,
 'Slovo života Praha':('T','Word of Life Church (Církev Slovo života, charismatic)','Církev Slovo života (charismatická)'),
 'RCCG Rehoboth Prague':RCCG,'Redeemed Christian Church Of God, Covenant Parish. Prague, Czech Republic.':RCCG,
 'The Church of Pentecost, Prague':('T','The Church of Pentecost (Ghana-based Pentecostal)','The Church of Pentecost (letniční, ghanská)'),
 'Dunamis International Gospel Centre':('T','Dunamis International Gospel Centre (Pentecostal, Nigerian)','Dunamis International Gospel Centre (letniční)'),
 'Christ Embassy Praha':('T','Christ Embassy (Pentecostal, Nigerian)','Christ Embassy (letniční)'),
 'AG Prague':('T','Assemblies of God','Assemblies of God (letniční)'),
 'ICF Praha':('T','ICF movement (International Christian Fellowship, charismatic free church)','hnutí ICF (charismatická svobodná církev)'),
 'Filadelfia Church Prague':('T','Ukrainian Pentecostal (Christians of Evangelical Faith)','ukrajinští letniční (křesťané evangelické víry)'),
 'Українська Церква Християн Віри Євангельської - УЦХВЄ М.Прага':('T','Ukrainian Church of Christians of Evangelical Faith (Pentecostal)','Ukrajinská církev křesťanů evangelické víry (letniční)'),
 'Letniční Společenství':('T','Pentecostal (name and listing)','letniční (název a záznam)'),
 'Jesus is Lord Church Prague':('T','Pentecostal (name and listing)','letniční (název a záznam)'),
 'Destiny Church Prague':('T','Pentecostal-charismatic (church website)','letniční a charismatické (web sboru)'),
 'Life Church':('T','Pentecostal-charismatic (church website)','letniční a charismatické (web sboru)'),
 'Církev Oáza':('T','Pentecostal-charismatic (church website)','letniční a charismatické (web sboru)'),
 'Faith Community Church':('V','International evangelical church (church website)','mezinárodní evangelikální sbor (web sboru)'),
 'International Church of Prague':('V','International Church of Prague (interdenominational evangelical)','International Church of Prague (mezidenominační evangelikální)'),
 'Heart Prague International Church':('V','International evangelical church (church website)','mezinárodní evangelikální sbor (web sboru)'),
 'Armáda spásy':('V','The Salvation Army','Armáda spásy'),'Církev Armáda spásy - sbor Praha':('V','The Salvation Army','Armáda spásy'),
 'Biblická církev Praha':('V','Bible Church (Biblická církev)','Biblická církev'),
 'Біблійна церква в Празі':('V','Ukrainian Bible Church (evangelical)','Ukrajinská biblická církev (evangelikální)'),
 'Církevní sbor ECAV v Praze':('E','Evangelical Church of the Augsburg Confession (Slovak Lutheran)','Evangelická církev augsburského vyznání (slovenští luteráni)'),
 'Luterská evangelická církev augsbuského vyznání - pražský sbor':('E','Lutheran Evangelical Church A.C. in the Czech Republic','Luterská evangelická církev a. v. v ČR'),
 'ESUMC':('V','English-speaking United Methodist Church','Anglicky mluvící sbor Evangelické církve metodistické'),'Sbor ECM Praha 2':ECM,'Sbor ECM Horní Počernice':ECM,
 'Sbor Alberta Schweitzera':HU,'Sbor CČSH Praha–Spořilov':HU,'CČSH Hloubětín':HU,'Husité NO Vyšehrad':HU,
 'Biserica Ortodoxa Romana Sf. Arh. Mihail':('O','Romanian Orthodox Church','Rumunská pravoslavná církev'),
 'Ελληνορθόδοξη ενορία της Πράγας':('O','Greek Orthodox (Ecumenical Patriarchate)','řecká pravoslavná farnost'),
 'The coptic church in the Czech Republic':('O','Coptic Orthodox Church','Koptská pravoslavná církev'),
 'Պրահայի «Սուրբ Հոգի» եկեղեցական համայնք / Arm. Church community of Prague':('O','Armenian Apostolic Church','Arménská apoštolská církev'),
 '프라하한마음교회':('V','Korean evangelical church (church website)','korejský evangelikální sbor (web sboru)'),
 '체코 프라하 꼬빌리시 한인교회':('V','Korean evangelical church (church website)','korejský evangelikální sbor (web sboru)'),
 'SafePoint Praha':('D','Seventh-day Adventist Church (SafePoint church plant)','Církev adventistů sedmého dne (SafePoint)')}
NICE={'CB Praha 1 - Soukenická':'Církev bratrská Praha 1 – Soukenická','Církev Bratrská':'Církev bratrská Praha 4','CB Dejvice':'Církev bratrská Praha 6 – Dejvice','CB Skalka':'Církev bratrská Skalka','CB Bohnice':'Církev bratrská Bohnice','CB Ládví':'Církev bratrská Ládví','CB Rajská Zahrada':'Církev bratrská Rajská zahrada',
 'Redeemed Christian Church Of God, Covenant Parish. Prague, Czech Republic.':'RCCG Covenant Parish Prague','Biserica Ortodoxa Romana Sf. Arh. Mihail':'Biserica Ortodoxă Română Sf. Arh. Mihail (sv. archanděl Michael)',
 'Ελληνορθόδοξη ενορία της Πράγας':'Řecká pravoslavná farnost (Ελληνορθόδοξη ενορία της Πράγας)','Պրահայի «Սուրբ Հոգի» եկեղեցական համայնք / Arm. Church community of Prague':'Arménská církevní obec Svatého Ducha',
 '프라하한마음교회':'Prague Hanmaum Korean Church (프라하한마음교회)','체코 프라하 꼬빌리시 한인교회':'Kobylisy Korean Church (꼬빌리시 한인교회)','The coptic church in the Czech Republic':'Koptská pravoslavná církev v ČR',
 'Українська Церква Християн Віри Євангельської - УЦХВЄ М.Прага':'Ukrajinská církev křesťanů evangelické víry (УЦХВЄ Прага)','Біблійна церква в Празі':'Biblická církev v Praze (Біблійна церква)',
 'Luterská evangelická církev augsbuského vyznání - pražský sbor':'Luterská evangelická církev a. v. – pražský sbor','Církev Armáda spásy - sbor Praha':'Armáda spásy – sbor Praha'}
ov=pd.read_pickle(R+'ov_in.pkl');ovs=[];seen=set()
def oaddr(x):
    try:
        a=x[0];return ', '.join(v for v in [a.get('freeform'),a.get('locality')] if v)
    except Exception: return ''
for nm,(g,den,dencs) in OVR.items():
    rs=ov[ov.name==nm]
    if not len(rs): print('missing overture',nm);continue
    for r in rs.itertuples():
        key=(round(r.la,3),round(r.lo,3),g)
        if key in seen: continue
        seen.add(key)
        w=''
        try: w=r.websites[0]
        except Exception: pass
        if re.search(r'facebook|instagram|youtube|t\.me|taplink|wix\.com/|cb\.cz/diakonie',w or ''): w=''
        ovs.append(dict(src='ov',n=NICE.get(nm,nm),la=float(r.la),lo=float(r.lo),g=g,w=w,den=den,den_cs=dencs,ids=['ov:'+r.id[:16]],a=oaddr(r.addresses),dirn='Overture',ev='name and listing' if '(' in den and ('listing' in den or 'website' in den) else 'church body or website'))
print('osm',len(out),'wd',len(WDL),'catalogue',sum(1 for a in apha if a['la']),'dirs',len(dirs),'overture',len(ovs),'not used',len(nog))
# ---------- merge: catalogue churches attach to the OSM/Wikidata point they were placed on, else nearest same-name point
merged=[dict(o,srcs={'osm'}) for o in out]
for a in apha:
    if a['la'] is None: continue
    tgt=None
    if a['hit'] and a['hit'][0]=='osm': tgt=merged[a['hit'][1]]
    else:
        for m in merged:
            if m['g'] in ('C',None) and dist((a['la'],a['lo']),(m['la'],m['lo']))<60 and (toks(a['n'])&toks(m['n']) or not m['n']): tgt=m;break
    w=a['pw'];w=('https://'+w) if w and not w.startswith('http') else w
    nm=re.sub(r'\s+',' ',a['n'].rsplit(',',1)[0]);nm=nm[0].upper()+nm[1:]
    if tgt and 'aph' in tgt['srcs']: tgt=None
    if tgt:
        tgt['srcs'].add('aph');tgt['ids'].append('aph:'+a['n']);tgt['n_dir']=nm;tgt['g']='C';tgt['dirn']='Archdiocese';tgt['par']=a['par'];tgt['reg']=a['reg']
        if not tgt.get('w'): tgt['w']=w
        if not tgt.get('a'): tgt['a']=a['a']
        if a['how']=='wd': tgt['wd']=tgt.get('wd') or WDL[a['hit'][1]]['q']
    else:
        d=dict(src='aph',n=nm,la=a['la'],lo=a['lo'],g='C',w=w,den='',ids=['aph:'+a['n']],a=a['a'],srcs={'aph'},dirn='Archdiocese',par=a['par'],reg=a['reg'],n_dir=nm,placed=a['how'])
        if a['how']=='wd': d['wd']=WDL[a['hit'][1]]['q'];d['srcs'].add('wd')
        merged.append(d)
for e in WDL:
    best=None;bd=1e9
    for m in merged:
        d=dist((e['la'],e['lo']),(m['la'],m['lo']))
        if m.get('wd')==e['q']: best,bd=m,0;break
        if (d<40 or (d<200 and toks(e['n'])&toks(m.get('n_dir') or m['n']))) and d<bd: best,bd=m,d
    if best:
        best['srcs'].add('wd');best['wd']=best.get('wd') or e['q'];best['rel']=' '.join(e['rel'])
        if not best.get('en') and e['en']: best['en']=e['en']
        if not best['g']: best['g']=fam('',e['n'],best['rel'])
def similar(a,b): return bool(toks(a['n'])&toks(b.get('n_dir') or b['n'] or ''))
dadd=0
for c in dirs+ovs:
    best=None;bd=1e9
    for m in merged:
        d=dist((c['la'],c['lo']),(m['la'],m['lo']))
        ok=(d<80 and (m['g'] in (c['g'],None,'V') or similar(c,m))) or (d<300 and similar(c,m) and m['g'] in (c['g'],None))
        if ok and m['g'] not in ('C',) and d<bd and not (c['src']!='ov' and (set(m['srcs'])&{'cce','bjb','sda','sk','ang'})) and not (c['src']=='ov' and (set(m['srcs'])&{'cce','bjb','sda','sk','ang'}) and m['g']!=c['g']): best,bd=m,d
    if best and not (c['src']=='ov' and 'ov' in best['srcs']):
        best['srcs'].add(c['src']);best['g']=c['g'];best['dirn']=c['dirn'];best['den']=c['den'];best['den_cs']=c['den_cs'];best.setdefault('n_dir',c['n'])
        if c['src']!='ov': best['n_dir']=c['n']
        best.setdefault('ev',c.get('ev'))
        for k in('w','a'):
            if not best.get(k): best[k]=c[k]
    else:
        c=dict(c);c['srcs']={c['src']};merged.append(c);dadd+=1
print('merged',len(merged),'list/listing added',dadd,'excluded',len(excl),collections.Counter(x[1] for x in excl))
json.dump(dict(cong=[dict(m,srcs=sorted(m['srcs'])) for m in merged],excl=excl,nog=nog,adrop=adrop),open(W+'churches0.json','w'),ensure_ascii=False,indent=0)
print(collections.Counter(m['g'] for m in merged));print(collections.Counter(tuple(sorted(m['srcs'])) for m in merged))
