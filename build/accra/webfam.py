# give a family to V/N/F churches whose own website names a denomination or network (at least two mentions, one family clearly ahead)
import json,re,collections,sys
sys.path.insert(0,'/tmp/acc/build');from classify import RULES,norm
W=json.load(open('/tmp/acc/web.json'));C=json.load(open('/tmp/acc/churches0.json'))
SPEC=[(k,re.compile(p)) for k,p in RULES if k in ('O','D','S','E','P','W','L','A','T','K')]+[('B',re.compile(r'BAPTIST CONVENTION|BAPTIST CHURCH'))]
SPEC.append(('C',re.compile(r'\bROMAN CATHOLIC|\bCATHOLIC CHURCH|\bARCHDIOCESE OF ACCRA')))
# words that only show membership of a council or a guest, not the church's own denomination
NOISE=re.compile(r'GHANA PENTECOSTAL AND CHARISMATIC COUNCIL|CHRISTIAN COUNCIL OF GHANA|NATIONAL ASSOCIATION OF CHARISMATIC|\bGPCC\b|\bNACCC\b')
fam={}
for u,t in W.items():
    if not t: continue
    T=NOISE.sub(' ',norm(t[:200000]))
    cnt=collections.Counter()
    for k,r in SPEC: cnt[k]+=len(r.findall(T))
    top=cnt.most_common(2)
    if top and top[0][1]>=2 and (len(top)==1 or top[0][1]>=2*top[1][1]): fam[u]=top[0][0]
n=collections.Counter()
for c in C:
    if c['g'] in ('V','N','F') and c.get('w') in fam:
        n[(c['g'],fam[c['w']])]+=1;c['g']=fam[c['w']];c['why']='website text'
print('websites read',sum(1 for v in W.values() if v),'of',len(W),'families found',len(fam),dict(n))
json.dump(C,open('/tmp/acc/churches0.json','w'),ensure_ascii=False)
