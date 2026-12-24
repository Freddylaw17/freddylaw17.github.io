# clean the merged Budapest list: drop hospital, care-home, prison, military and school chapels, wayside crosses and unnamed
# points; merge duplicates; set denomination (English / Hungarian) and the evidence for it
import json,re,collections,math,unicodedata
import geopandas as gpd,pandas as pd
from shapely.geometry import Point
W='/tmp/bp/'
D=json.load(open(W+'churches0.json'));C=D['cong']
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326)
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',(s or '').lower()) if unicodedata.category(c)!='Mn')
def ar(c):
    p=Point(c['lo'],c['la']);h=U[U.contains(p)];return (h.n.iloc[0],h.dz.iloc[0]) if len(h) else (None,None)
def dist(a,b): return math.hypot((a['la']-b['la'])*111200,(a['lo']-b['lo'])*111320*0.675)
CROSS=re.compile(r'^\s*(kapolna$|pince-kapolna|kokarda|feszulet|kereszt$|kalvaria|harangl|harangt|szoborfulke|keplet|ima ?sarok|oltar$|lourdes-i barlang)',re.I)
INST=re.compile(r'korhaz|klinik|rendelo|szanator|temeto|sirkert|bortonbv|bortonm|bv intezet|bortön|börtön|laktanya|honved|katonai|reptér|repter|repuloter|gimnazium|iskola|ovoda|egyetemi kapolna|foiskola|kollegium|idosek|szeretetotthon|otthon|hospice|intezet|parlament|kiralyi palota|szalloda|hotel|bevasarlo|plaza|repulotér',re.I)
NONMAIN=re.compile(r'csaladok jezusban|esszenus|^magyarorszagi baptista egyhaz$|izraelita|zsido|buddh|krisna|hindu|iszlam|muszlim|ujapostoli|new apostolic|unitarius|unitarian|jehova|mormon|utolso napok',re.I)
drop=[];keep=[]
for c in C:
    n=(c.get('n') or c.get('n_dir') or '').strip();f=fold(n)
    body=bool(set(c['srcs'])&{'mis','evl','sda'})
    if re.search(r'^felhaz kereszteny centrum$',f): drop.append((n,'no longer meeting (the movement ended its gatherings in 2018)'));continue
    if NONMAIN.search(f+' '+fold(c.get('w') or '')): drop.append((n,'non-mainstream body (left out)'));continue
    if INST.search(f): drop.append((n,'hospital, care-home, cemetery, prison, military, school or college chapel'));continue
    if CROSS.search(f): drop.append((n,'wayside cross, calvary or bell tower'));continue
    if not n:
        if c.get('g') and c.get('bld') in ('church','cathedral'): c['unnamed']=1
        else: drop.append(('(no name)','map point with no name and no listing'));continue
    if not body and c.get('g') is None and c.get('bld') not in ('church','cathedral','chapel') and not re.search(r'templom|egyhaz|gyulekezet|kapolna|church|plebania|imahaz|bazilika|szekesegyhaz|kozosseg',f):
        drop.append((n,'map point with no church name or tradition'));continue
    key=re.sub(r'[^a-z]','',f)
    dup=[k for k in keep if (k['g']==c['g'] or not c['g'] or not k['g']) and key and dist(k,c)<150 and re.sub(r'[^a-z]','',fold(k.get('n') or k.get('n_dir') or ''))==key]
    if not dup: dup=[k for k in keep if k['g']==c['g'] and c['g'] and dist(k,c)<25]
    if dup:
        k=dup[0];k['ids']+=c['ids'];k['srcs']=sorted(set(k['srcs'])|set(c['srcs']))
        for f2 in ('w','a','den','g','n_dir','en'):
            if not k.get(f2) and c.get(f2): k[f2]=c[f2]
        continue
    keep.append(c)
_k=[]
for c in keep:
    if fold(c.get('n'))=='misezohely' and any(o is not c and o['g']=='C' and dist(o,c)<50 for o in keep): drop.append((c['n'],'second Mass place inside a church already shown'));continue
    _k.append(c)
keep=_k
OD={'serbian_orthodox':('Serbian Orthodox Church – Eparchy of Buda','Szerb Ortodox Egyház – Budai Egyházmegye'),'russian_orthodox':('Russian Orthodox Church – Diocese of Budapest and Hungary','Orosz Ortodox Egyház – Budapesti és Magyarországi Egyházmegye'),
 'bulgarian_orthodox':('Bulgarian Orthodox Church','Bolgár Ortodox Egyház'),'romanian_orthodox':('Romanian Orthodox Church','Román Ortodox Egyház'),'greek_orthodox':('Ecumenical Patriarchate (Greek Orthodox)','Konstantinápolyi Ökumenikus Patriarchátus (görögkeleti)'),
 'orthodox':('Orthodox Church','Ortodox egyház'),'armenian_apostolic':('Armenian Apostolic Church','Örmény Apostoli Egyház'),'coptic_orthodox':('Coptic Orthodox Church','Kopt Ortodox Egyház'),'hungarian_orthodox':('Hungarian Orthodox Church (Moscow Patriarchate)','Magyar Ortodox Egyház')}
NAMED=[(r'szerb|serbian','O','serbian_orthodox'),(r'orosz ortodox|russian orth|pravoslav','O','russian_orthodox'),(r'bolgar|bulgarian','O','bulgarian_orthodox'),(r'roman ortodox|romanian orth','O','romanian_orthodox'),
 (r'gorogkeleti|gorog ortodox|greek orth|ecumenical','O','greek_orthodox'),(r'magyar ortodox','O','hungarian_orthodox'),(r'kopt|coptic','O','coptic_orthodox'),(r'ormeny apostoli|armenian apostolic','O','armenian_apostolic')]
FAMD={'C':('Roman Catholic Church','Római Katolikus Egyház'),'G':('Hungarian Greek Catholic Church','Magyar Görögkatolikus Egyház'),'R':('Reformed Church in Hungary','Magyarországi Református Egyház'),
 'L':('Evangelical Lutheran Church in Hungary','Magyarországi Evangélikus Egyház'),'P':('Baptist Church of Hungary','Magyarországi Baptista Egyház'),'M':('Hungarian Methodist Church','Magyarországi Metodista Egyház'),
 'D':('Seventh-day Adventist Church in Hungary','Hetednapi Adventista Egyház'),'A':('Church of England (Diocese in Europe)','Anglikán Egyház (Európai Egyházmegye)'),'O':('Orthodox Church','Ortodox egyház'),
 'T':('Pentecostal or charismatic church','Pünkösdi vagy karizmatikus gyülekezet'),'V':('Evangelical or free church','Evangéliumi vagy szabadegyházi gyülekezet')}
EVN=[(r'^magyar punkosdi egyhaz$|^mpe ','T','Hungarian Pentecostal Church (Magyar Pünkösdi Egyház)','Magyar Pünkösdi Egyház'),(r'szabadkereszteny','V','Free Christian congregation (Szabadkeresztény Gyülekezet)','Szabadkeresztény Gyülekezet'),(r'kereszteny advent','V','Christian Advent Community (Adventist, not Seventh-day Adventist)','Keresztény Advent Közösség'),(r'feleledesi kozosseg|revival','T','Revival Fellowship (Pentecostal)','Feléledési Közösség (pünkösdi)'),(r'krisztus keresztje','V','Krisztus Keresztje Keresztény Egyház (independent)','Krisztus Keresztje Keresztény Egyház (független)'),(r'meltosag napja|mindenki temploma|megbekeles haza|evangeliumi testverkozosseg|oltalom','M','Hungarian Evangelical Fellowship (MET, Wesleyan tradition)','Magyarországi Evangéliumi Testvérközösség (MET)'),(r'golgota','V','Calvary Chapel (Golgota)','Golgota Keresztény Gyülekezet (Calvary Chapel)'),(r'krisztus szeretete','T','Love of Christ Church (charismatic)','Krisztus Szeretete Egyház'),(r'chog|isten egyhaza|feszek kereszteny','T','Church of God (Cleveland) in Hungary','Isten Egyháza'),(r'apostoli\\.hu|naphegy kereszteny','T','Apostolic Church in Hungary','Magyarországi Apostoli Egyház'),(r'church of pentecost','T','The Church of Pentecost (Ghana)','The Church of Pentecost'),(r'woori|korean|koreai','V','Korean church','Koreai gyülekezet'),(r'chinese|kinai','V','Chinese church','Kínai gyülekezet'),(r'szabad evangeliumi','V','Free Evangelical Church (Szabad Evangéliumi Gyülekezet)','Szabad Evangéliumi Gyülekezet'),(r'danube|international church','V','International evangelical church (English-speaking)','Nemzetközi evangéliumi gyülekezet (angol nyelvű)'),(r'international baptist','P','International Baptist Church (English-speaking)','Nemzetközi baptista gyülekezet (angol nyelvű)'),(r'riverside church','T','Riverside Church (charismatic)','Riverside Church (karizmatikus)'),(r'hit gyulekezet','T','Faith Church (Hit Gyülekezete)','Hit Gyülekezete'),(r'punkosdi|pentecost','T','Hungarian Pentecostal Church or other Pentecostal body','Magyar Pünkösdi Egyház vagy más pünkösdi közösség'),
 (r'evangeliumi punkosdi','T','Evangelical Pentecostal Fellowship','Evangéliumi Pünkösdi Közösség'),(r'isten gyulekezet','T','Assemblies of God (Isten Gyülekezete)','Isten Gyülekezete'),(r'vineyard','T','Vineyard','Vineyard'),
 (r'keresztyen testver|plymouth|brethren','V','Christian Brethren (Keresztyén Testvérgyülekezet)','Keresztyén Testvérgyülekezet'),(r'nazarenus','V','Church of the Nazarene','Názáreti Egyház'),(r'udvhadsereg|salvation army','V','Salvation Army','Üdvhadsereg'),
 (r'szabadkeresztyen|szabadegyhaz','V','Free Christian church','Szabadkeresztyén gyülekezet'),(r'evangeliumi kereszteny|evangelical free','V','Evangelical Christian church','Evangéliumi keresztény gyülekezet'),
 (r'presbiterian|presbyterian|scottish|skot','R','Church of Scotland (St Columba’s, Budapest)','Skót Egyház (Budapesti Skót Misszió)'),(r'anglikan|anglican|st margaret','A','Church of England (Diocese in Europe)','Anglikán Egyház (Európai Egyházmegye)')]
for c in keep:
    c['ar'],c['dz']=ar(c);n=fold((c.get('n') or '')+' '+(c.get('n_dir') or ''));d=(c.get('den') or '').lower()
    hit=False
    for rx,g,k in NAMED:
        if re.search(rx,n) or d==k: c['g']='O';c['den'],c['den_ro']=OD[k];c['ev']='name' if re.search(rx,n) else 'OpenStreetMap denomination tag';hit=True;break
    if not hit:
        for rx,g,en,hu in EVN:
            if re.search(rx,n): c['g']=g;c['den'],c['den_ro'],c['ev']=en,hu,'name';hit=True;break
    if not hit:
        if c.get('g') in FAMD:
            c['den'],c['den_ro']=FAMD[c['g']]
            s=set(c['srcs'])
            c['ev']='church body list' if (s&{'mis'} and c['g'] in 'CG') or (s&{'evl'} and c['g']=='L') or (s&{'sda'} and c['g']=='D') else ('OpenStreetMap denomination tag' if d and d not in('christian','protestant') else 'name or listing category')
            if c['g'] in 'TV' and c['ev']!='church body list': pass
        else: c['den'],c['den_ro'],c['ev']='','',''
    if c['g']=='G' and re.search(r'ormeny',n): c['den'],c['den_ro']=('Armenian Catholic Church','Örmény Katolikus Egyház')
    if c['g'] in (None,'X') and re.search(r'\b(szent|boldog|szuz|maria|jezus szive|nagyboldogasszony|kisboldogasszony)',n): c['g']='C';c['den'],c['den_ro']=FAMD['C'];c['ev']='name'
    if not c.get('g'): c['g']='X'
print('kept',len(keep),'dropped',len(drop));print(collections.Counter(c['g'] for c in keep));print(collections.Counter(x[1] for x in drop))
print(collections.Counter(c['den'] for c in keep).most_common(30))
for c in keep:
    if c['g'] in 'XVT': print(c['g'],c['n'] or c.get('n_dir'),c['srcs'],c.get('a'),c.get('w'),c.get('den'))
json.dump(dict(cong=keep,drop=drop,excl=D['excl'],nog=D['nog']),open(W+'churches1.json','w'),ensure_ascii=False,indent=0)
