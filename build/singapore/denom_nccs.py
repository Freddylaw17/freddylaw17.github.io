import json,re
W='/tmp/sg/'
L=[x.strip(' •\t\xa0') for x in open(W+'dir/78021927.html.txt').read().split('\n')]
L=[x for x in L if x]
s=L.index('FOUNDER MEMBERS'); e=L.index('ASSOCIATE MEMBERS')
HEAD={'The Diocese of Singapore (Anglican)':('E','Anglican Diocese of Singapore'),'The Lutheran Church in Singapore':('L','Lutheran Church in Singapore'),
'The Methodist Church in Singapore':('M','Methodist Church in Singapore'),'The Presbyterian Church in Singapore':('P','Presbyterian Church in Singapore'),
'The Salvation Army':('I','The Salvation Army'),'Mar Thoma Syrian Church in Singapore':('O','Mar Thoma Syrian Church'),'The Assemblies of God of Singapore':('T','Assemblies of God of Singapore')}
cur=None;rows=[]
for x in L[s+1:e]:
    if x in HEAD: cur=HEAD[x];continue
    if x in ('Chinese Annual Conference','Emmanuel Tamil Annual Conference','Trinity Annual Conference'): continue
    if x=='Church of Singapore' and cur and cur[1].startswith('Assemblies'): cur=('T','Church of Singapore');continue
    if x=='Evangelical Free': cur=('F','Evangelical Free Church of Singapore');continue
    if x=='CONGREGATIONAL MEMBERS': cur=(None,'NCCS congregational member');continue
    if x=='St Thomas Orthodox Syrian Cathedral': rows.append((x,'O','Malankara Orthodox Syrian Church'));continue
    if cur: rows.append((x,)+cur)
json.dump(rows,open(W+'nccs_members.json','w'),indent=0)
import collections;print(len(rows),collections.Counter(r[2] for r in rows))
print([r for r in rows if r[2]=='Church of Singapore'][:8])
