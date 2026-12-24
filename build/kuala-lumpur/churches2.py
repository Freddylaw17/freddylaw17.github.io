# Families, networks, duplicate checks, privacy rule and placement for the Kuala Lumpur list -> work/churches.json
import json,re,math,collections,geo
W='/tmp/kl/work/'
M=json.load(open(W+'merged.json'))
def dist(a,b): return math.hypot((a[0]-b[0])*110950,(a[1]-b[1])*110600)
SRC={'arch':'Archdiocese of Kuala Lumpur parish directory','mcm':'Methodist Church in Malaysia church directory','ang':'Anglican Diocese of West Malaysia church listing','gpm':'Presbyterian Church in Malaysia (GPM) church list','elcm':'Evangelical Lutheran Church in Malaysia congregation list','sda':'Seventh-day Adventist church finder (Peninsular Malaysia)','bre':'Public list of Brethren assemblies'}
# OSM-only churches: family and network, checked by name against public knowledge of each body
NET=[(r'gospel hall|gospel centre|gospel chapel|imbi road chapel|^life chapel','V','Christian Brethren (gospel hall)'),
 (r'assembly of god|assemblies of god|^elim|tabernacle of david|calvary church|glad tidings','T','Assemblies of God of Malaysia'),
 (r'kingdomcity','T','Kingdomcity'),(r'dumc|dream centre','T','DUMC (Damansara Utama Methodist Church origin, independent charismatic)'),
 (r'full gospel|pe[sn]tecostal|charismatic|new creation|gereja charis','T',''),
 (r'sidang injil borneo|\bsib\b','V','Sidang Injil Borneo (SIB)'),(r'evangelical free','V','Evangelical Free Church of Malaysia'),(r'church of christ','V','Churches of Christ'),
 (r'zbcm|zomi baptist','B','Zomi Baptist (Myanmar community)'),(r'baptis','B',''),
 (r'marthoma|mar thoma','O','Mar Thoma Syrian Church'),(r'orthodox syrian|theotokos','O','Malankara Orthodox Syrian Church'),(r'russian orthodox','O','Russian Orthodox Church'),
 (r'bccm','L','Basel Christian Church of Malaysia'),(r'lutheran','L','Lutheran Church in Malaysia'),
 (r'bible-presbyterian','P','Bible-Presbyterian'),(r'presbyterian','P',''),(r'methodist|卫理','G','Methodist Church in Malaysia'),(r'圣公会|anglican','E','Anglican Diocese of West Malaysia'),
 (r'adventist','A','Seventh-day Adventist Church'),(r'st\.? ignitius|st\.? ignatius|francis of assisi','C','Archdiocese of Kuala Lumpur')]
DENT={'baptist':'B','pentecostal':'T','assemblies_of_god':'T','charismatic':'T','lutheran':'L','methodist':'G','catholic':'C','roman_catholic':'C','anglican':'E','presbyterian':'P','seventh_day_adventist':'A','syriac_orthodox':'O','russian_orthodox':'O','orthodox':'O','evangelical':'T','free_evangelical':'V'}
DROP=re.compile(r'^luther centre$',re.I)  # Lutheran Church in Malaysia office building
RENAME={'St Ignitius Church':'Church of St Ignatius','Pestecostal Church of Malaysia':'Pentecostal Church of Malaysia','Hope Community Baptist Chursh':'Hope Community Baptist Church','圣公会沙叻秀救主堂':'Anglican Church of the Saviour, Salak South','吉胆卫理公会':'Pulau Ketam Methodist Church','ZBCM':'Zomi Baptist Church Malaysia','SSMC church':'SSMC Church','Orthodox Syrian Church':'St Mary\u2019s Orthodox Syrian Cathedral','Sidang Injil Borneo KL':'SIB Kuala Lumpur','Seventh-Day Adventist Church':'Seventh-day Adventist Church','Cathedral of St. Mary The Theotokos':'St Mary’s Orthodox Syrian Cathedral','Westley Methodist Church':'Wesley Methodist Church'}
out=[]
for d in M['D']:
    pc=(re.findall(r'\b(\d{5})\b',d['a']) or [''])[-1]
    hide=d['res']
    p='building' if d['how'] in ('building','pin') else 'street' if d['how']=='street' else 'area'
    la,lo=d['ll']
    if hide and p!='building':
        c=geo.pc_centre(pc)
        if c: la,lo=c;p='area'
    out.append(dict(n=d['n'],g=d['g'],src='d',ti='d',sk=d['src'],osm=d.get('osm',''),la=la,lo=lo,p=p,a='' if hide else re.sub(r'\s+',' ',d['a']).strip(' ,.'),z=pc,w=d['w'],L=d['L'],dn=d['dn']))
# the same church listed twice in one directory: keep the better-placed record
RANK={'building':0,'street':1,'area':2}
key=lambda n:re.sub(r'[^a-z]','',n.lower().replace('saint','st').replace('church',''))
best={}
for o in out:
    k_=(o['g'],key(o['n']))
    if k_ not in best or RANK[o['p']]<RANK[best[k_]['p']]: best[k_]=o
n0=len(out);out=[o for o in out if best[(o['g'],key(o['n']))] is o];print('directory duplicates dropped',n0-len(out))
dups=[];kept=0
for c in M['osm']:
    if DROP.search(c['n']): continue
    nm=RENAME.get(c['n'],c['n']);g,dn='I',''
    for pat,gg,net in NET:
        if re.search(pat,c['n'],re.I): g,dn=gg,net;break
    else:
        g=DENT.get(c['den'],'I')
    if g=='I' and DENT.get(c['den']): g=DENT[c['den']]
    # an OSM church of the same family within 400 m of a directory church, or the same name within 3 km, is the same congregation
    hit=[o for o in out if (o['g']==g and dist((o['la'],o['lo']),c['ll'])<400) or (o['n'].lower()==nm.lower() and dist((o['la'],o['lo']),c['ll'])<3000)]
    if hit:
        h=min(hit,key=lambda o:dist((o['la'],o['lo']),c['ll']))
        tk=lambda n:set(re.findall(r'[a-z]{4,}',n.lower()))-{'church','methodist','chinese','gospel','baptist','lutheran','anglican','presbyterian','adventist','seventh','kuala','lumpur'}
        if h['p']!='building' and h['a'] and (tk(h['n'])&tk(nm)): h['la'],h['lo'],h['p'],h['osm']=c['ll'][0],c['ll'][1],'building',c['id']
        dups.append((nm,h['n']));continue
    out.append(dict(n=nm,g=g,src='s',ti='s',sk='osm',osm=c['id'],la=c['ll'][0],lo=c['ll'][1],p='building',a='',z='',w=c['w'],L=[],dn=dn))
print('dropped as duplicates',len(dups));[print('  ',a,'=',b) for a,b in dups]
for c in out:
    L=set(c['L'])
    for pat,l in [(r'chinese|cina|华|卫理',"Chinese"),(r'tamil',"Tamil"),(r'\bbm\b|bahasa|gereja','Bahasa Malaysia'),(r'zomi|chin\b|myanmar','Myanmar languages'),(r'english','English')]:
        if re.search(pat,c['n'],re.I) and c['ti']=='s': L.add(l)
    c['L']=sorted(L)
print(len(out),collections.Counter(c['g'] for c in out),collections.Counter(c['p'] for c in out),collections.Counter(c['ti'] for c in out))
print('Independent:',[c['n'] for c in out if c['g']=='I'])
json.dump(out,open(W+'churches.json','w'),ensure_ascii=False,indent=0)
