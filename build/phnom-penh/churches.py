# Phnom Penh churches: hand-checked OpenStreetMap places of worship + Overture Maps (2026-12-16) church listings (pick.py),
# merged when the same family lies within 150 m, or the same name within 2 km. Denomination or network from name/website.
import json,re,math,collections,sys
sys.path.insert(0,'/tmp/pp/build');from pick import P
from shapely.geometry import shape,Point
from shapely.ops import unary_union
W='/tmp/pp/work/'
d=json.load(open(W+'cands.json'))
A=json.load(open(W+'areas.json'))['features'];CITY=unary_union([shape(f['geometry']) for f in A])
FAMN={'C':'Catholic','A':'Anglican','O':'Orthodox','K':'Khmer Evangelical Church (C&MA)','B':'Baptist','M':'Methodist','P':'Presbyterian and Reformed','G':'Pentecostal and charismatic','D':'Seventh-day Adventist','F':'Other Protestant (Lutheran, Mennonite, Nazarene, Salvation Army, Churches of Christ, Calvary Chapel)','I':'Evangelical, network not identified'}
def dist(a,b): return math.hypot((a['la']-b['la'])*110600,(a['lo']-b['lo'])*109000)
def norm(s): return re.sub(r'\s+',' ',re.sub(r'[^a-z0-9\u1780-\u17ff\uac00-\ud7a3\u4e00-\u9fff ]',' ',(s or '').lower())).strip()
GEN=r'\b(church|of|the|phnom|penh|pp|cambodia|in|catholic|baptist|ព្រះវិហារ|ក្រុមជំនុំ|ពួកជំនុំ)\b'
def core(s): return re.sub(r'\s+',' ',re.sub(GEN,' ',norm(s))).strip()
C=[]
DROP={70:'mis-pinned duplicate of St George',192:'Facebook page of St Joseph, pinned far from the church',3:'no name recorded'}
REN={5:'Child Jesus Church (Boeung Tumpun)',213:'Cambodia Pentecostal Holiness Church',332:'Phum Mol Church',280:'Khmer Evangelical Church (C&MA) Phnom Penh',412:"Potter's House Church Russey Keo",160:'Chong Prek Baptist Church',91:'Jesus Loves You Church',76:'Trang Ta Banh Church',228:'Children of Light Church',358:'Cambodia Friendship Alliance Church',305:'Holy Khmer Tabernacle Church (DTC Cambodia)',204:'Berea Church of Phnom Penh',297:'Good Shepherd Christian Fellowship',281:'Phnom Penh Unity Church',80:'Tuol Pong Vision Church',398:'Phnom Penh Onnuri Church',324:'Church of Christ Our Peace',325:'Church of Christ Our Peace',44:'Anglican Church of the Good Shepherd',46:'Every Nation Church Cambodia'}
for i,f in P.items():
    if i in DROP: continue
    c=dict(d[i]);c['g']=f;c['i']=i
    c['name']=(c.get('en') if c['src']=='osm' and c.get('en') and not re.search(r'[\u1780-\u17ff]',c.get('en')) and not c.get('n','').isascii() else '') or c.get('n') or c.get('en')
    c['km']=c.get('km') or (c['n'] if c['src']=='osm' and re.search(r'[\u1780-\u17ff]',c.get('n','')) else '')
    if i in REN: c['name']=REN[i];c['fixed']=1
    if not CITY.buffer(0.0003).contains(Point(c['lo'],c['la'])): print('outside city',i,c['name']);continue
    C.append(c)
par=list(range(len(C)))
def fnd(i):
    while par[i]!=i: par[i]=par[par[i]];i=par[i]
    return i
for i in range(len(C)):
    for j in range(i+1,len(C)):
        a,b=C[i],C[j];dd=dist(a,b);ca,cb=core(a['name']),core(b['name'])
        samen=ca and cb and (ca==cb or (len(ca)>5 and len(cb)>5 and (ca in cb or cb in ca)))
        if (a['g']==b['g'] and dd<150 and (samen or a['src']!=b['src'] or a['g'] in 'CAO')) or (samen and a['g']==b['g'] and dd<2000) or (ca and ca==cb and len(ca)>3 and a['g']==b['g'] and not (a['src']=='osm' and b['src']=='osm' and dd>3000)) or (dd<40 and samen):
            par[fnd(i)]=fnd(j)
G=collections.defaultdict(list)
for i,c in enumerate(C): G[fnd(i)].append(c)
def best(g):
    osm=[c for c in g if c['src']=='osm']
    return max(osm,key=lambda c:(c.get('bld',False),len(c['name']))) if osm else max(g,key=lambda c:c.get('conf',0))
NET=[(r'anglican|christ our peace|平安堂|church of (the )?good shepherd','Anglican Church of Cambodia (Diocese of Singapore)'),(r'orthodox','Russian Orthodox Church (Moscow Patriarchate)'),(r'new life fellowship|\bnlf\b|nlfcambodia','New Life Fellowship of Churches Cambodia'),(r'gracejvc|jesus village','Grace Jesus Village Church network'),
 (r'every nation|victory family','Every Nation'),(r'city harvest|chc-cambodia','City Harvest Church'),(r'kingdomcity','Kingdomcity'),(r'potter|ប៉ទ័រ','Potter\'s House Christian Fellowship'),
 (r'\bica\b|international christian assembly','International Christian Assembly'),(r'agape assemblies|assemblies of god','Assemblies of God'),(r'full gospel|\bcfg\b','Full Gospel Church'),
 (r'pentecostal holiness|ពេនទីកុស','Pentecostal Holiness Church of Cambodia'),(r'redeemed christian church','Redeemed Christian Church of God'),(r'christ embassy','Christ Embassy'),
 (r'lighthouse christian assembly','Lighthouse Christian Assembly'),(r'icf|international christian fellowship','International Christian Fellowship (interdenominational)'),
 (r'cnecintl|crossroads','CNEC / Partners International'),(r'methodist','Methodist Church in Cambodia'),(r'presbyterian|ព្រេសប៊ី|westminster','Presbyterian Church in Cambodia'),
 (r'reformed presbyterian','Reformed Presbyterian Church'),(r'mennonite','Mennonite Church'),(r'lutheran','Cambodia Lutheran Church'),(r'nazarene','Church of the Nazarene'),
 (r'salvation army','The Salvation Army'),(r'church of christ|psc church','Churches of Christ'),(r'calvary chapel','Calvary Chapel'),(r'adventist|\bsda\b','Seventh-day Adventist Church'),
 
 (r'c&ma|ទំនប់ទឹក|tum ?nup|យេរូសាឡិមថ្មី|new jerusalem|\bkec\b','Khmer Evangelical Church (Christian and Missionary Alliance)'),(r'bible baptist|liberty bible','Independent Bible Baptist'),
 (r'bethany baptist','Bethany Baptist (Cambodia Baptist Union)'),(r'baptist|បាប់ទីស្ទ','Baptist (convention not identified)'),
 (r'[\uac00-\ud7a3]|onnuri|korean','Korean-language congregation'),(r'[\u4e00-\u9fff]|chinese','Chinese-language congregation')]
CAT={'st. joseph':'Apostolic Vicariate of Phnom Penh (cathedral parish)'}
out=[]
for g in G.values():
    b=dict(best(g));fam=collections.Counter(c['g'] for c in g).most_common(1)[0][0];b['g']=fam
    txt=' '.join((c['name'] or '')+' '+(c.get('w') or '')+' '+(c.get('km') or '') for c in g).lower()
    dn=''
    if fam=='C': dn='Apostolic Vicariate of Phnom Penh'
    else:
        for rx,nm in NET:
            if re.search(rx,txt): dn=nm;break
    if fam=='B' and 'Baptist' not in dn: dn='Baptist (convention not identified)'
    if fam=='M': dn='Methodist Church in Cambodia'
    if fam=='P' and 'Presbyterian' not in dn: dn='Presbyterian Church in Cambodia'
    if fam=='K': dn='Khmer Evangelical Church (Christian and Missionary Alliance)'
    if fam=='D': dn='Seventh-day Adventist Church'
    b['dn']=dn
    b['km']=next((c['km'] for c in g if c.get('km')),'') or next((re.search(r'[\u1780-\u17ff][\u1780-\u17ff\u200b ]+',c['name']).group(0).strip() for c in g if re.search(r'[\u1780-\u17ff]',c['name'] or '')),'')
    nm=b['name']
    fx=[c['name'] for c in g if c.get('fixed')]
    if fx: nm=fx[0]
    if re.search(r'[\u1780-\u17ff]',nm):
        lat=[c['name'] for c in g if c['name'] and not re.search(r'[\u1780-\u17ff]',c['name'])]
        m=re.sub(r'[\u1780-\u17ff\u200b]+','',nm).strip(' -–/');nm=m if len(m)>4 else (lat[0] if lat else nm)
    b['name']=re.sub(r'\s{2,}',' ',nm).strip(' -')
    b['srcs']=sorted(set(c['src'] for c in g));b['osm']=';'.join(c['id'] for c in g if c['src']=='osm');b['ov']=';'.join(c['id'] for c in g if c['src']=='ov')
    b['bld']=any(c.get('bld') for c in g if c['src']=='osm')
    ws=[c.get('w') for c in g if c.get('w')];w=next((x for x in ws if not re.search(r'facebook|youtube|youtu\.be|t\.me|maps\.app|goo\.gl|google\.com|twitter|instagram|tiktok',x)),'')
    b['w']=w;b['a']=next((c['a'] for c in g if c['src']=='osm' and c.get('a')),'')
    b['n_src']=len(g);out.append(b)
print(len(out),collections.Counter(c['g'] for c in out));print(collections.Counter(c['dn'] for c in out).most_common(40))
print('unknown',sum(1 for c in out if not c['dn']))
json.dump(dict(ch=out,fams=FAMN),open(W+'churches.json','w'),ensure_ascii=False,indent=0)
for c in sorted(out,key=lambda c:c['g']): print(c['g'],c['i'],c['srcs'],c['name'],'|',c['km'],'|',c['dn'],'|',c['w'])
# ---- what was left out (for the Method tab)
XN={6,33,34,35,49,50,65,67,69,118,134,135,205,206,235,236,237,294,303,304,313,314,315,321,328,337,338,379,380,392,185,262,390,346}
EXCL_ORG={7,18,52,68,73,85,92,123,126,127,130,143,170,200,230,253,254,267,288,312,322,326,327,333,364,378,382,387,397,415,16,382,264,191,179,307,238}
picked=set(P);drop=collections.Counter()
for i,c in enumerate(d):
    if i in picked: continue
    t=(c.get('n') or '')+' '+(c.get('en') or '')
    if i in XN: drop['Bodies outside mainstream Christianity (Latter-day Saints, Jehovah\u2019s Witnesses, New Apostolic, True Jesus, Oneness and similar)']+=1
    elif i in EXCL_ORG or re.search(r'ministr|mission(?! church)|school|bible society|fellowship cambodia$|office|internship|dorm|ccop|jesuit|pastoral|faith cambodia',t,re.I): drop['Offices, schools, seminaries, ministries and prayer houses (not a congregation)']+=1
    elif c['src']=='ov' and c.get('cat') in ('christian_place_of_worship','baptist_place_of_worship','religious_organization') and re.search(r'church|ព្រះវិហារ|ក្រុមជំនុំ|教会|교회|fellowship',t,re.I) and not re.search(r'វត្ត|wat |pagoda|buddh|ព្រះពុទ្ធ',t,re.I): drop['Church listings with low confidence or no clear identity (may be a home or a closed page)']+=1
    else: drop['Other religions, shops, and places with “ព្រះវិហារ” (temple or church) in the name']+=1
for k in DROP: drop['Records with no name or pinned far from the church']+=1
drop['Same church in more than one record (counted once)']=len(C)-len(out)
drop['Listed church outside Phnom Penh']=sum(1 for i in P if i not in DROP)-len(C)
print(dict(drop))
J=json.load(open(W+'churches.json'));J['drop']=dict(drop);json.dump(J,open(W+'churches.json','w'),ensure_ascii=False,indent=0)
