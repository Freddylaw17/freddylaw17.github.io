# Villages (li) of Taipei City + New Taipei City with population, age, growth and income -> /tmp/tp/areas.json
import json,csv,re,collections
from shapely import wkt
A=json.load(open('/tmp/tp/admin.json'))
for a in A: a['g']=wkt.loads(a['geom'])
D=[a for a in A if a['lv']=='7']
FIX={'灰磘里':'灰\U000fffa8里','瓦磘里':'瓦\U000fffa8里','獇寮里':'\U000fffb5寮里','濂新里':'濓新里','濂洞里':'濓洞里','復國里':'富國里'}
def rd(fn):
    out={}
    for r in csv.DictReader(open(fn,encoding='utf-8-sig')):
        if r['區域別'].startswith(('臺北市','新北市')): out[(r['區域別'],r['村里'])]=r
    return out
P=rd('/tmp/tp/raw/pop11511.csv');P0=rd('/tmp/tp/raw/pop10912.csv')
INC={}
for r in csv.DictReader(open('/tmp/tp/raw/inc112.csv',encoding='utf-8-sig')):
    k=[x for x in r.keys() if '縣市' in x][0]
    INC[(r[k],r['村里'])]=r
def ages(r,lo,hi):
    s=0
    for a in range(lo,hi+1):
        for g in ('男','女'):
            k=f'{a}歲-{g}' if a<100 else '100歲以上-'+g
            s+=int(r.get(k,0) or 0)
    return s
out=[];miss=collections.Counter()
DEN={}
for d in D: DEN[d['name'],d['city']]=d
for v in [a for a in A if a['lv']=='9']:
    p=v['g'].representative_point()
    d=next(d for d in D if d['city']==v['city'] and d['g'].contains(p))
    dk=v['city']+d['name'];vn=FIX.get(v['name'],v['name'])
    r=P[(dk,vn)];r0=P0.get((dk,vn))
    pop=int(r['人口數']);u15=ages(r,0,14);o65=ages(r,65,100)
    chg=None
    if r0 and int(r0['人口數'])>=100: chg=100*((pop/int(r0['人口數']))**(1/5.92)-1)
    else: miss['pop2020']+=1
    ir=INC.get((dk,vn)) or INC.get((dk,v['name']))
    if not ir: miss['inc']+=1
    out.append(dict(id=r['區域別代碼'][:8]+'-'+v['name'],code=r['區域別代碼'],name=v['name'],en=(v.get('en') or '').replace(' Village',''),b=d['name'],ben=(d.get('en') or '').replace(' District',''),city=v['city'],
        pop=pop,hh=int(r['戶數']),u15=100*u15/pop if pop else None,o65=100*o65/pop if pop else None,chg=chg,
        med=float(ir['中位數']) if ir else None,q1=float(ir['第一分位數']) if ir else None,units=int(ir['納稅單位(戶)']) if ir else None,geom=v['geom'],dcode=r['區域別代碼'][:8]))
print(len(out),sum(o['pop'] for o in out),miss)
json.dump(out,open('/tmp/tp/areas.json','w'),ensure_ascii=False)
