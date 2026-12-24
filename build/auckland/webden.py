# Denomination from the church's own website: read the home page (and /about) of each "Independent and other" church
# with a website and look for a stated affiliation. Results cached in /tmp/akl/work/webden.json, applied in merge via apply_web().
import json,re,subprocess,concurrent.futures as cf,html
W='/tmp/akl/work/'
C=json.load(open(W+'churches.json'))['cong']
RX=[('B','Baptist Churches of New Zealand',r'baptist churches of new zealand|baptist union|member of the baptist|nz baptist|baptist\.org\.nz'),
 ('T','Assemblies of God in New Zealand',r'assemblies of god|agnz\.org'),('T','Elim Church of New Zealand',r'elim church|elim movement|elim\.org\.nz'),('T','Acts Churches (formerly Apostolic)',r'acts churches|acts\.org\.nz'),
 ('T','C3 Church Global',r'\bc3 church global|c3church'),('T','Vineyard Churches Aotearoa',r'vineyard churches|association of vineyard'),('T','Equippers Church',r'equippers'),('T','Destiny Church',r'destiny church'),('T','Foursquare Gospel Church',r'foursquare'),('T','Every Nation',r'every nation'),('T','Hillsong Church',r'hillsong'),('T','Liberty Church',r'liberty church'),('T','Redeemed Christian Church of God',r'redeemed christian church of god'),('T','City Impact Church',r'city impact church'),
 ('P','Presbyterian Church of Aotearoa New Zealand',r'presbyterian church of aotearoa|presbyterian\.org\.nz|presbytery of'),('G','Methodist Church of New Zealand',r'methodist church of new zealand|methodist\.org\.nz'),('G','Wesleyan Methodist Church of New Zealand',r'wesleyan methodist'),
 ('E','Anglican Church in Aotearoa, New Zealand and Polynesia',r'anglican diocese|anglican church in aotearoa'),('M','Brethren (assembly)',r'christian community churches|brethren'),('V','Church of the Nazarene',r'church of the nazarene'),('V','Reformed Churches of New Zealand',r'reformed churches of new zealand'),('V','Christian and Missionary Alliance',r'missionary alliance'),('V','Churches of Christ',r'churches of christ'),
 ('A','Seventh-day Adventist Church',r'seventh-day adventist'),('L','Lutheran Church of New Zealand',r'lutheran church of new zealand'),('K','Congregational Christian Church of Samoa',r'congregational christian church of samoa|efks'),('P','Korean Presbyterian',r'korean presbyterian|대한예수교장로회|장로교|장로회'),('G','Korean Methodist',r'감리교|korean methodist'),('T','Korean Assemblies of God',r'순복음|full gospel')]
def get(u):
    if not u.startswith('http'): u='http://'+u
    out=''
    for v in (u,u.rstrip('/')+'/about'):
        try:
            r=subprocess.run(['curl','-sL','-m','15','-A','Mozilla/5.0 (compatible; churchmaps.org)',v],capture_output=True,timeout=20)
            out+=r.stdout.decode('utf-8','ignore')[:400000]
        except Exception: pass
    t=html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<script.*?</script>|<style.*?</style>','',out,flags=re.S|re.I))).lower()
    return t
todo={c['w'] for c in C if c['g']=='I' and c['w']}
try: R=json.load(open(W+'webden.json'))
except Exception: R={}
todo=[u for u in todo if u not in R]
with cf.ThreadPoolExecutor(16) as ex:
    for u,t in zip(todo,ex.map(get,todo)):
        hits=[(g,n) for g,n,rx in RX if re.search(rx,t)]
        R[u]=hits[0] if len(hits)>=1 and len({h[0] for h in hits})==1 else (hits[0] if hits and len(hits)<=2 else None)
        R[u+'#len']=len(t)
json.dump(R,open(W+'webden.json','w'),ensure_ascii=False)
print('sites',len(todo),'with affiliation',sum(1 for k,v in R.items() if not k.endswith('#len') and v))
for k,v in R.items():
    if v and not k.endswith('#len'): print(k,v)
