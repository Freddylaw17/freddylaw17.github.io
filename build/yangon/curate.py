# Hand-checked list of Yangon churches from Overture Maps places and OpenStreetMap (Overpass, kumi mirror, data to 1 Jun 2026).
# Keeps only church congregations of established denominations with a public listing; leaves out offices, conventions, seminaries,
# schools, youth groups, ministries, house churches, independent congregations and non-mainstream bodies.
import json,re,math,duckdb,collections
R='/tmp/ygn/raw/';W='/tmp/ygn/work/'
MBC='Myanmar Baptist Convention'
RULES=[ # (regex on name, family, denomination)
 (r'armenian', 'O','Armenian Apostolic Church'),
 (r'catholic', 'C','Catholic Archdiocese of Yangon'),
 (r'karen baptist|kayin.*baptist|segaw|sgaw|pwo karen|brayton|vinton|cole karen|kyeemyindaing sanchaung|kskbc|okkyin', 'B','Karen Baptist Convention ('+MBC+')'),
 (r'pwo', 'B','Pwo Karen Baptist Conference ('+MBC+')'),
 (r'kachin|jinghpaw', 'B','Kachin Baptist Convention ('+MBC+')'),
 (r'asho', 'B','Asho Chin Baptist Convention ('+MBC+')'),
 (r'tedim|zomi|siyin|zotung|lutuv|matupi|\blai\b|chin baptist', 'B','Chin Baptist churches ('+MBC+' member conventions)'),
 (r'\bwa baptist', 'B','Wa Baptist Convention ('+MBC+')'),
 (r'gospel bap?tist', 'B','Gospel Baptist Church (Myanmar)'),
 (r'reformed baptist|biblical baptist|^faith baptist', 'B','Baptist, outside the '+MBC),
 (r'^judson church|^immanuel baptist church$|u naw|seminary hill', 'B',MBC),
 (r'south okkalapa church|christ\'s church \(ahlone\)', 'B','Baptist (association not stated)'),
 (r'baptist|နှစ်ခြင်း', 'B','Baptist (association not stated)'),
 (r'catholic|cathedral of the immaculate|st\.? ?mary.?s? cathedral|စိန့်မေရီ|စိန္ေမရီ|st\.? ?lazarus|st\.? ?gemma|our lady|epiphany|st\.? ?jude|st\.? ?theresa|st\.? ?francis|st\.? ?fransis|st\.? ?augustine|st\.? ?anthony|st\.? ?edward|peter and paul|st\.? john de britto|innocent children|saint john.s$|st\.? john.s catholic|st\.? ?joseph|ဂ်ိဳးဇက္', 'C','Catholic Archdiocese of Yangon'),
 (r'anglican|holy trinity cathedral|တြိနတိ|st\.? ?gabriel|holy cross church|christ the king church', 'A','Church of the Province of Myanmar (Anglican), Diocese of Yangon'),
 (r'upper myanmar', 'M','Methodist Church, Upper Myanmar'),
 (r'independent methodist', 'M','Independent Methodist Church of Myanmar'),
 (r'kuo.?yu|methodist english|telugu methodist|christ methodist|grace methodist|special section methodist', 'M','Methodist Church, Lower Myanmar'),
 (r'methodist', 'M','Methodist (conference not stated)'),
 (r'presbyterian', 'P','Presbyterian Church of Myanmar'),
 (r'christian reformed', 'P','Christian Reformed Church in Myanmar'),
 (r'lutheran bethlehem', 'L','Lutheran Bethlehem Church'),
 (r'lutheran', 'L','Myanmar Lutheran Church'),
 (r'adventist|\bsda\b|seventh', 'D','Seventh-day Adventist Church (Myanmar Union Mission)'),
 (r'\ba\.?g\b|assembl(y|ies) of god|\bag church|\(ag\)| ag,', 'T','Assemblies of God of Myanmar'),
 (r'full gospel assembly', 'T','Full Gospel Assembly of Myanmar'),
 (r'foursquare', 'T','Foursquare Gospel Church of Myanmar'),
 (r'bethany myanmar', 'T','India Pentecostal Church of God (IPC) Myanmar'),
 (r'mara evangelical', 'E','Mara Evangelical Church'),
 (r'mro evangelical', 'E','Mro Evangelical Church'),
 (r'church of god in myanmar', 'E','Church of God in Myanmar (Evangelical)'),
 (r'church of christ', 'E','Churches of Christ in Myanmar'),
 (r'brethren|brethern', 'E','Christian Brethren'),
]
EXCL=re.compile(r'convention$|^myanmar baptist convention|mission cent|conference|mission news|mbcu|union \(|seminary$|seminary \(|theolog|bible (college|institute|society)|school|institute|college|youth|fellowship$|ministr|preschool|home for the aged|department|union mission|yangon mission hq|bishops|religious conference|council of churches|church of the province of myanmar$|lower myanmar$|local preachers|salesians|major seminary|iglesia ni cristo|united pentecostal|true jesus|house church|ruins|ancient portuguese|cathedra, anglican|sunday school|mict|endeavor|planting|mission-yam|music festival|gifts|makita|youth|research cent|sermons|mission zone|baptist mission$|bus stop',re.I)
FORCE_EX={'ov:7aace16a','ov:92228aa1','ov:5534dec2'}
EN={'မြင်သာနှစ်ခြင်းခရစ်ယာန်အသင်းတော်':'Myintha Baptist Christian Church မြင်သာနှစ်ခြင်းခရစ်ယာန်အသင်းတော်','သရက်တောကရင်နှစ်ခြင်းအသင်းတော်':'Thayettaw Karen Baptist Church, Insein သရက်တောကရင်နှစ်ခြင်းအသင်းတော်'}
def classify(n):
    for rx,f,d in RULES:
        if re.search(rx,n,re.I): return f,d
    return None
C=[]
ov=duckdb.connect().execute("select id,name,cat,confidence,websites,la,lo,operating_status from '"+R+"ov.parquet'").fetchall()
for i,n,cat,conf,web,la,lo,st in ov:
    if not n or (st and st!='open') or (cat or '').startswith('buddhist'): continue
    n=re.sub(r'\s+',' ',n).strip(' .').replace('Fransis','Francis').replace('Bapist','Baptist').replace('Brethern','Brethren')
    C.append(dict(src='o',id='ov:'+i,n=n,cat=cat or '',la=la,lo=lo,w=(web[0] if web else ''),conf=conf))
for e in json.load(open(R+'osm.json'))['elements']:
    t=e['tags'];c=e.get('center',e);n=t.get('name:en') or t.get('name') or ''
    if t.get('religion') not in (None,'christian') or not n: continue
    if re.search('[\u1000-\u109f]',n) and t.get('name:en'): n=t['name:en']
    n=n.replace('Fransis','Francis').replace('Bapist','Baptist').replace('Brethern','Brethren')
    C.append(dict(src='s',id=e['type'][0]+str(e['id']),n=n,nl=t.get('name') if t.get('name')!=n and re.search('[\u1000-\u109f]',t.get('name') or '') else '',cat=t.get('denomination') or '',la=c['lat'],lo=c['lon'],w=t.get('website',''),conf=1.0))
# OSM tag: unnamed Anglican church at the Christ the King Church point (Insein) confirms its denomination
K=[];drop=collections.Counter()
for c in C:
    key=c['id'][:11] if c['src']=='o' else c['id']
    if key in FORCE_EX or EXCL.search(c['n']) or (abs(c['la']-16.7842)<0.0002 and abs(c['lo']-96.1529)<0.0002): drop['excluded']+=1;continue  # one shared office point carries six ministry listings
    c['n']=EN.get(c['n'].split('-')[0].strip(),c['n'])
    r=classify(c['n'])
    if not r and c['src']=='s' and c['cat'] in ('catholic','roman_catholic'): r=('C','Catholic Archdiocese of Yangon')
    if not r and c['src']=='s' and c['cat']=='baptist': r=('B','Baptist (association not stated)')
    if not r and c['src']=='o' and c['cat']=='roman_catholic_place_of_worship': r=('C','Catholic Archdiocese of Yangon')
    if not r and c['src']=='o' and c['cat']=='anglican_or_episcopal_place_of_worship': r=('A','Church of the Province of Myanmar (Anglican), Diocese of Yangon')
    if not r and c['src']=='o' and c['cat']=='baptist_place_of_worship': r=('B','Baptist (association not stated)')
    if not r: drop['no denomination found']+=1;continue
    c['g'],c['net']=r;K.append(c)
def d(a,b): return math.hypot((a['la']-b['la'])*111320,(a['lo']-b['lo'])*106500)
def toks(n): return set(w for w in re.findall(r'[a-z]{3,}',n.lower()) if w not in ('church','yangon','the','saint','catholic','baptist','anglican','methodist','myanmar'))
K.sort(key=lambda c:(c['src']!='s',-c['conf']))  # OSM first (building outline), then best Overture listing
out=[]
for c in K:
    dup=None
    for o in out:
        if o['g']!=c['g']: continue
        dd=d(o,c)
        if dd<60 and o['net']!=c['net'] and not (toks(o['n'])&toks(c['n'])): continue
        to,tc=toks(o['n'])-{'cathedral','church'},toks(c['n'])-{'cathedral','church'}
        if dd<60 or (dd<400 and (to&tc or not tc or not to)) or (dd<2000 and to and tc and (to<=tc or tc<=to)): dup=o;break
    if dup:
        dup.setdefault('also',[]).append(c['id'])
        if dup['src']=='s' and c['src']=='o' and len(c['n'])>len(dup['n']) and not dup.get('n2'): dup['n2']=c['n']
        if not dup.get('w') and c.get('w'): dup['w']=c['w']
        continue
    out.append(c)
for c in out:
    c['ti']=c['src'];c['how']='list' if c['src']=='s' else 'name'
    ul=re.findall(r'[\u1000-\u109f][\u1000-\u109f\s()\-၊]*',c['n'])
    if ul and re.search('[A-Za-z]{3}',c['n']):
        c['ul']=' '.join(ul).strip();c['n']=re.sub(r'\s*[\u1000-\u109f][\u1000-\u109f\s()\-၊]*','',c['n']).strip(' -,')
    elif c.get('nl'): c['ul']=c['nl']
    if c.get('n2') and len(toks(c['n']))<=1 and toks(c['n'])<=toks(c['n2'])|{'church'}:
        n2=re.sub(r'\s*[\u1000-\u109f][\u1000-\u109f\s()\-၊]*','',c['n2']).strip(' -,')
        if n2: c['n']=n2
    c['n']=c['n'].replace('Fransis','Francis').replace('Bapist','Baptist').replace('Brethern','Brethren').replace('Caholh','Caholh')
    n=c['n']
    n=re.sub(r'\s*[-–]\s*(MBCY|YLBC|MCFB|CNCY|TAC|Yangon Local Church)$','',n);n=re.sub(r'\s*\((YZBC|KBC)\)$','',n)
    n=re.sub(r'^Yangon Kachin Baptist Church,.*','Yangon Kachin Baptist Church',n);n=re.sub(r'\bSt\.(?=\S)','St. ',n).replace("St. Gabriel'S","St. Gabriel's").replace('Pauls\'','Paul')
    n=n.replace('Tedim Baptist Church - Yangon','Tedim Baptist Church, Yangon').replace('Vinton Memories','Vinton Memorial').replace('Church(','Church (').replace(' -orthopaedic hospital',' (Orthopaedic Hospital)')
    n=n.replace('\u200b','').replace('St. GABRIEL',"St. Gabriel's").strip()
    if n==n.lower(): n=n.title()
    c['n']=n
    c['ev']=c['id']
print(len(C),'candidates',dict(drop),'kept before dedupe',len(K),'after',len(out))
print(collections.Counter(c['g'] for c in out))
json.dump(out,open(W+'churches.json','w'),ensure_ascii=False,indent=0)
for c in sorted(out,key=lambda c:(c['g'],c['n'])): print(c['g'],c['src'],'|',c['n'],'|',c.get('ul',''),'|',c['net'][:40],'|',round(c['la'],4),round(c['lo'],4),len(c.get('also',[])))
