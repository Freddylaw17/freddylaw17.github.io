# Denomination / network evidence for churches the name rule put in "Independent and other"
# Sources: NCCS member list (nccs.org.sg, read 22 Dec 2026), church websites (scanned 22 Dec 2026), OpenStreetMap tags, church names.
import json,re,csv
W='/tmp/sg/'
NCCS='https://nccs.org.sg/about/members/full-founder-members/'
C={c['id']:c for c in json.load(open(W+'churches_prenom.json'))['cong']}
OV={}   # id -> dict(g, dm, src, url, quote)
def put(i,g,dm,src,url,quote=''):
    OV[i]=dict(g=g,dm=dm,src=src,url=url,quote=quote[:300])
# 1. NCCS founder/full member lists (directory)
for i,n,g0,nn,g,lab in json.load(open(W+'nccs_matched.json')):
    if g: put(i,g,lab,'NCCS member list',NCCS,'Listed under "'+lab+'" as "'+nn+'"')
    elif g0=='I': put(i,'I','Independent (NCCS congregational member)','NCCS member list',NCCS,'Listed under "Congregational members" as "'+nn+'"')
# 2. church websites (quotes from the scan)
WEB={'RS95SS0041F':('T','Independent Pentecostal (Alliance of Pentecostal & Charismatic Churches)','became an independent Pentecostal Charismatic church, part of the Alliance of Pentecostal & Charismatic Churches of Singapore'),
 }
hits=json.load(open(W+'webhits.json'))
web={f.split('/')[-1][:-5]:json.load(open(f)) for f in __import__('glob').glob(W+'web/*.json')}
def q(i,rx):
    for u,t in web[i]['pages'].items():
        m=re.search(rx,t,re.I)
        if m: return u,re.sub(r'\s+',' ',t[max(0,m.start()-60):m.end()+80])
    return None,''
RULES=[('Kingdom Life Community Church','T','Independent Pentecostal (Alliance of Pentecostal & Charismatic Churches)',r'independent Pentecostal Charismatic church'),
 ('Pilgrim Covenant Church','P','Reformed Presbyterian (independent)',r'Reformed Presbyterian Church'),
 ('Shalom Church, Singapore','B','Reformed Baptist',r'Reformed Baptist'),
 ('Evangel Family Church','T','Pentecostal (independent)',r'Pentecostal in tradition'),
 ('Mennonite Church (Singapore), The','I','Mennonite',r'MENNONITE CHURCH'),
 ('Citivision Church of Christ','I','Churches of Christ',r'Churches of Christ'),
 ('Church of Christ - Lim Ah Pin Road','I','Churches of Christ',r'undenominational'),
 ('Church of Christ, Pasir Panjang, Singapore','I','Churches of Christ',r'Church of Christ \(USA\)'),
 ('Faith Church (Singapore)','T','Word of Faith (independent charismatic)',r'Word of Faith'),
 ('German Speaking Protestant Congregation In Singapore','I','Evangelical Church in Germany (EKD) congregation abroad',r'EKD'),
 ('GKY (Singapore) Church','I','GKY (Gereja Kristus Yesus)',r'Gereja'),
 ('Church of Singapore','T','Church of Singapore',r'Charismatic Local Church Network'),
]
byname={}
for i,c in C.items(): byname.setdefault(c['n'],[]).append(i)
for n,g,dm,rx in RULES:
    for i in byname.get(n,[]):
        if i in web:
            u,s=q(i,rx)
            weak=i in OV and OV[i]['dm'].startswith('Independent (NCCS')
            if u and (i not in OV or weak): put(i,g,dm+(' – NCCS congregational member' if weak else ''),'church website',u,s)
# 3. names and OpenStreetMap tags that state the body
NAME=[(r'^church of christ\b(?! the)|^church of christ of malaya',None,'I','Churches of Christ'),
 (r"danish seamen",None,'L','Church of Denmark (Lutheran) seamen\'s church'),
 (r"norwegian seamen",None,'L','Church of Norway (Lutheran) seamen\'s mission'),
 (r'holy grace presby church',None,'P','Presbyterian Church in Singapore'),
 (r'c\.n\.e\.c',None,'I','CNEC (Christian Nationals\' Evangelism Commission)'),
 (r'calvary chapel',None,'I','Calvary Chapel'),
 (r'^the salvation army$',None,'I','The Salvation Army'),
 (r'yishun christian church \(council\)',None,'I','Joint council of the Anglican and Lutheran Yishun Christian Church'),
 (r'grace communion church',None,'I','Grace Communion International'),
 (r'sisters of the infant jesus',None,'C','Catholic (religious order chapel)')]
for i,c in C.items():
    if c['g']!='I' or (i in OV and not OV[i]['dm'].startswith('Independent (NCCS')): continue
    for rx,_,g,dm in NAME:
        if re.search(rx,c['n'],re.I): put(i,g,dm+(' – NCCS congregational member' if i in OV else ''),'name',c['w'] or '','Name: '+c['n']); break
# OpenStreetMap denomination tag
P={f"{t[0]}{t[1]}":t[4] for t in json.load(open(W+'osm/pow.json'))}
for i,c in C.items():
    if c['g']=='I' and i not in OV and c['osm']:
        d=(P.get(c['osm']) or {}).get('denomination')
        if d=='church_of_christ': put(i,'I','Churches of Christ','OpenStreetMap tag','https://www.openstreetmap.org/'+{'w':'way','n':'node','r':'relation'}[c['osm'][0]]+'/'+c['osm'][1:],'denomination=church_of_christ')
# 4. not congregations / out of scope
DROP={'Christian Disciples Church':'non-Trinitarian since 2005-09 (Eric Chang, The Only True God); left out like other non-Trinitarian bodies',
      'OMF International':'mission agency office, not a congregation',
      'Festival of Praise Fellowship':'inter-church worship event organiser, not a congregation'}
DUP={'Ow170722312':'same building as Church of Divine Mercy (Catholic parish, charity register)'}
json.dump({'ov':OV,'drop':DROP,'dup':DUP},open(W+'denom_overrides.json','w'),indent=0)
with open(W+'denom_evidence.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','church','family_before','family_after','denomination_or_network','source','source_url','evidence'])
    for i,o in sorted(OV.items(),key=lambda x:C[x[0]]['n']):
        w.writerow([i,C[i]['n'],C[i]['fm'],dict((k,n) for k,n,_ in json.load(open(W+'churches_prenom.json'))['fam'])[o['g']],o['dm'],o['src'],o['url'],o['quote']])
import collections
moved=[i for i,o in OV.items() if C[i]['g']=='I' and o['g']!='I']
lab=[i for i,o in OV.items() if C[i]['g']=='I' and o['g']=='I']
print('overrides',len(OV),'moved out of I',len(moved),'labelled but stay I',len(lab))
print(collections.Counter(OV[i]['dm'] for i in moved))
print(collections.Counter(OV[i]['dm'] for i in lab))
print(collections.Counter(o['src'] for o in OV.values()))
