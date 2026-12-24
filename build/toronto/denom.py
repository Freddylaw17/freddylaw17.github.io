# Identify the denomination or network of churches left as "Independent and other":
# (1) the church's name, (2) gifts to denominational bodies in CRA qualified-donee returns, (3) the church's own website.
import json,re,csv,collections,html as H
W='/tmp/tor/work/';R='/tmp/tor/raw/'
CH=json.load(open(W+'churches.json'));cong=CH['cong']
# (family, network label, pattern) — most specific first
NET=[('T','Pentecostal Assemblies of Canada',r'pentecostal assemblies of canada|\bpaoc\b'),
('T','Redeemed Christian Church of God',r'redeemed christian church of god|\brccg\b'),
('T','Church of Pentecost',r'church of pentecost'),
('T','Deeper Life Bible Church',r'deeper (christian )?life'),
('T','Living Faith Church (Winners)',r'living faith church|winners.? chapel'),
('T','Christ Apostolic Church',r'christ apostolic church'),
('T','Apostolic Church of Pentecost',r'apostolic church of pentecost|\bacop\b'),
('T','New Testament Church of God',r'new testament church of god'),
('T','Church of God of Prophecy',r'church of god of prophecy'),
('T','Church of God (Cleveland)',r'church of god in (ontario|canada|eastern canada)|church of god \(cleveland|churchofgod\.org'),
('T','Church of God in Christ',r'church of god in christ|\bcogic\b'),
('T','Foursquare',r'foursquare'),('T','Vineyard',r'vineyard (church|canada|usa)'),('T','Elim',r'\belim (fellowship|pentecostal|church)'),
('T','Assemblies of God',r'assembl(y|ies) of god'),('T','Full Gospel',r'full gospel'),('T','Christ Embassy',r'christ embassy|loveworld'),
('T','Mountain of Fire and Miracles',r'mountain of fire'),('T','Celestial Church of Christ',r'celestial church of christ'),('T','Cherubim and Seraphim',r'cherubim and seraphim'),
('T','Indian Pentecostal Church',r'indian pentecostal|\bipc\b'),('T','Spanish Pentecostal',r'pentecostal (hispan|latin)'),
('T','Word of Faith (Copeland, Hagin, Wommack)',r'kenneth copeland|kenneth hagin|andrew wommack|word of faith'),
('G','Christian and Missionary Alliance',r'christian and missionary alliance|\bc ?& ?ma\b|alliance church'),
('G','Free Methodist Church in Canada',r'free methodist'),('G','Wesleyan Church',r'wesleyan'),('G','Church of the Nazarene',r'nazarene'),
('G','Evangelical Missionary Church',r'evangelical missionary church|\bemcc\b'),('G','Evangelical Free Church',r'evangelical free church|\befcc\b'),
('G','Associated Gospel Churches',r'associated gospel churches|\bagc\b(?! ?mtg)'),('G','Evangelical Covenant Church',r'evangelical covenant|covenant church of canada'),
('G','Church of God (Anderson)',r'church of god \(anderson|chog\.ca'),('G','Holiness',r'\bholiness\b'),('G','Acts 29 / Every Nation / C2C',r'acts ?29|every nation|c2c network'),
('B','Fellowship of Evangelical Baptist Churches',r'fellowship of evangelical baptist|fellowship baptist|\bfebc\b|fellowship pacific'),
('B','Canadian Baptists of Ontario and Quebec',r'canadian baptists of ontario|\bcboq\b|baptist convention of ontario'),
('B','Canadian National Baptist Convention',r'canadian national baptist|southern baptist|\bcnbc\b'),('B','Spiritual Baptist',r'spiritual baptist'),
('B','Baptist (other)',r'\bbaptist church\b'),
('P','Christian Reformed Church',r'christian reformed'),('P','Presbyterian Church in Canada',r'presbyterian church in canada'),('P','Korean Presbyterian',r'korean presbyterian|presbyterian church in korea|\bpck\b|hapdong|tonghap|kosin'),
('P','Reformed or Presbyterian (other)',r'\bpresbyterian church\b|\breformed church\b'),
('M','Brethren (gospel halls and Bible chapels)',r'gospel hall|bible chapel|gospel chapel|brethren'),('M','Mennonite',r'mennonite'),
('L','Lutheran',r'lutheran'),('A','Seventh-day Adventist',r'seventh.day adventist'),
('E','Anglican Network in Canada',r'anglican network in canada|\banic\b|anglican church in north america|\bacna\b'),
('T','Pentecostal (other)',r'\bpentecostal church\b|\bapostolic church\b'),
('G','Methodist',r'\bmethodist\b'),('T','Charismatic or Pentecostal (by name)',r'\b(deliverance|miracle|holy ghost|anointed|revival|prophetic|apostolic|charismatic|glory|fire)\b')]
def match(text,allow_generic=True):
    for f,lab,rx in NET:
        if not allow_generic and lab.endswith('(by name)'): continue
        if re.search(rx,text,re.I): return f,lab
    return None
def strip(h):
    h=re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>',' ',h);h=re.sub(r'<[^>]+>',' ',h);return re.sub(r'\s+',' ',H.unescape(h))
# gifts
GIFTS=collections.defaultdict(collections.Counter)
for f in ('don24.csv','don25.csv','../raw2/don23.csv'):
    for x in csv.DictReader(open(R+f,encoding='latin-1')):
        try: a=float(x['Total Gifts'] or 0)
        except: a=0
        GIFTS[x['BN']][x['Donee Name'].upper().strip()]+=a
DONEE_NET=[(f,l,rx) for f,l,rx in NET if not l.endswith('(by name)') and not l.endswith('(other)') and not l.startswith('Word of Faith')]
ids={}
PROG=collections.defaultdict(str)
for f in ('../raw2/prog25.csv','../raw2/prog23.csv'):
    for x in csv.DictReader(open(R+f,encoding='latin-1')): PROG[x['BN']]+=' '+x['Description']
D=json.load(open(W+'D.json'));ID={(c['n'],c['la'],c['lo']):c['id'] for c in D['cong']}
st=collections.Counter()
for c in cong:
    c['nw']='';c['nws']=''
    m=match(c['n'],True)
    if not m or m[1].endswith('(other)') or m[1].endswith('(by name)'):
        for r in c['reg']:
            m2=match(r.get('n','')+' | '+r.get('acct',''),False)
            if m2 and not m2[1].endswith('(other)'): m=m2;break
    if m and (c['g']=='I' or c['g']==m[0]):
        if c['g']=='I': c['g']=m[0]
        if not m[1].endswith('(other)') and not m[1].endswith('(by name)'): c['nw'],c['nws']=m[1],'name'
        if c['g']==m[0] and m[1].endswith('(by name)'): c['nws']='name'
        st['name']+=1
        if c['nw']: continue
    if c['g']!='I' and c['nw']: continue
    # gifts
    best=None
    for r in c['reg']:
        for dn,a in GIFTS.get(r['bn'],collections.Counter()).most_common():
            for f,l,rx in DONEE_NET:
                if re.search(rx,dn,re.I) and a>=100: best=(f,l);break
            if best: break
        if best: break
    if best and (c['g'] in ('I',best[0])):
        c['g']=best[0];c['nw']=best[1];c['nws']='gifts';st['gifts']+=1;continue
    # charity programme text in the T3010 return
    if c['g']=='I':
        t=' '.join(PROG.get(r['bn'],'') for r in c['reg'])
        mm=None
        for f,l,rx in NET:
            if l.endswith('(by name)') or l.endswith('(other)'): continue
            if re.search(rx,t,re.I): mm=(f,l);break
        if mm: c['g'],c['nw'],c['nws']=mm[0],mm[1],'programs';st['programs']+=1;continue
    # website
    cid=ID.get((c['n'],c['la'],c['lo']))
    if cid and c['g']=='I':
        try: t=strip(open('/tmp/tor/web/pages/%s.html'%cid,errors='ignore').read())
        except FileNotFoundError: t=''
        if t:
            # require an affiliation phrase or an explicit body name
            mm=None
            for f,l,rx in NET:
                if l.endswith('(by name)') or l.endswith('(other)'): continue
                if re.search(rx,t,re.I): mm=(f,l);break
            if not mm:
                if re.search(r'pentecostal',t,re.I): mm=('T','Pentecostal (from website)')
                elif re.search(r'\bbaptist\b',t,re.I): mm=('B','Baptist (from website)')
            if mm: c['g']=mm[0];c['nw']=mm[1];c['nws']='website';st['website']+=1

# (4) PAOC church locator (public directory, Toronto postal codes), matched by place and name
import math
from rapidfuzz import fuzz
PAOC=[r for r in json.load(open('/tmp/dirs/paoc_all.json')) if ', ON, M' in r['Address']]
def kmd(a,b,c_,d):return math.hypot((a-c_)*111,(b-d)*80.4)
for r in PAOC:
    best=None
    for c in cong:
        if c['la'] is None or c['g'] not in ('I','T'): continue
        d=kmd(r['Lat'],r['Lng'],c['la'],c['lo']);s1=fuzz.token_set_ratio(r['Name'],c['n']);s2=fuzz.ratio(r['Name'].lower(),c['n'].lower())
        if (d<0.25 and s1>=60) or (d<1.0 and s2>=95):
            if not best or s1>best[0]: best=(s1,c)
    if best:
        c=best[1]
        if c['nw']!='Pentecostal Assemblies of Canada':
            st['directory']+=1;c['g']='T';c['nw']='Pentecostal Assemblies of Canada';c['nws']='directory'
# (5) corrections checked by hand
for c in cong:
    if re.search(r'metropolitan community church',c['n'],re.I): c['g']='G';c['nw']='Metropolitan Community Churches';c['nws']='name'
# (6) leave out non-mainstream groups the earlier filters missed (name or legal name)
import importlib.util
BADX=re.compile(open('/tmp/tor/build/merge.py').read().split('BAD=re.compile(r"',1)[1].split('",re.I)',1)[0],re.I)
keep=[]
for c in cong:
    names=[c['n']]+[r.get('n','') for r in c['reg']]+[r.get('acct','') for r in c['reg']]
    if any(BADX.search(x or '') for x in names): st['dropped non-mainstream']+=1;print('  drop',c['n']);continue
    keep.append(c)
cong[:]=keep
print(st)
fam=collections.Counter(c['g'] for c in cong);print(fam.most_common(),'I share',round(100*fam['I']/len(cong),1))
print(collections.Counter(c['nw'] for c in cong if c['nw']).most_common(40))
json.dump(CH,open(W+'churches.json','w'))
