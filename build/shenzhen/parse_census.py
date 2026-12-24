"""Parse 深圳市人口普查年鉴-2020 (上册) text (pdftotext -layout) into street-level CSV.
Usage: python3 parse_census.py up.txt out.csv"""
import re,sys,csv,collections
L=open(sys.argv[1],encoding='utf-8').read().split('\n')
def table_lines(code,nxt):
    starts=[i for i,l in enumerate(L) if re.match(r'^\s*'+re.escape(code)+r'\s+各县',l)]
    ends=[i for i,l in enumerate(L) if re.match(r'^\s*'+re.escape(nxt)+r'\s+各县',l)]
    s=starts[1]; e=[x for x in ends if x>s][0]; return L[s:e]
ROW=re.compile(r'^(\s*)(深圳市|\S+?(?:区|街道|镇|合作区))\s+((?:\d+(?:\.\d+)?\s*)+)$')
def blocks(lines):
    cur=[]; 
    for l in lines:
        if re.search(r'续表\s*\d+',l) and cur: yield cur; cur=[]
        cur.append(l)
    if cur: yield cur
def rows(block):
    for l in block:
        m=ROW.match(l.rstrip())
        if m: yield m.group(2), [float(x) for x in m.group(3).split()]
D=collections.OrderedDict(); parent={}
def put(name,k,v):
    D.setdefault(name,{})
    if k not in D[name]: D[name][k]=v
# 1-1
cur_d=None
for b in list(blocks(table_lines('1-1','1-2')))[:1]:
    for n,v in rows(b):
        put(n,'households',v[0]); put(n,'pop2020',v[3]); put(n,'male',v[4]); put(n,'female',v[5]); put(n,'sex_ratio',v[6])
# order & parents from 1-1 full (all blocks)
for b in blocks(table_lines('1-1','1-2')):
    for l in b:
        m=ROW.match(l.rstrip())
        if not m: continue
        n=m.group(2); ind=len(m.group(1))
        if n=='深圳市': continue
        if ind<=3: cur_d=n
        else: parent.setdefault(n,cur_d)
        D.setdefault(n,{})
# 1-1 may continue rows for later districts in later blocks of same column type (blocks with 7 cols & 户数 header)
for b in blocks(table_lines('1-1','1-2')):
    hdr=' '.join(b[:8])
    if '户数' in hdr and '性别比' in hdr:
        for n,v in rows(b):
            if len(v)==7: put(n,'households',v[0]); put(n,'pop2020',v[3]); put(n,'male',v[4]); put(n,'female',v[5]); put(n,'sex_ratio',v[6])
# 1-3 hukou elsewhere
for b in blocks(table_lines('1-3','1-4')):
    hdr=' '.join(b[:6])
    for n,v in rows(b):
        if len(v)<6: continue
        if '本县' in hdr: put(n,'hukou_elsewhere',v[0]); put(n,'hukou_same_district',v[3])
        elif '省外' in hdr: put(n,'hukou_other_gd',v[0]); put(n,'hukou_out_province',v[3])
# 1-5 ages
AGE=re.compile(r'(\d+岁及以上|\d+-\d+岁|\d+岁|合计)')
for b in blocks(table_lines('1-5','1-6')):
    labs=[]
    for l in b[:5]:
        f=AGE.findall(l)
        if f: labs=f; break
    for n,v in rows(b):
        if len(labs)>=1 and len(v)>=3: put(n,'age_'+labs[0],v[0])
        if len(labs)>=2 and len(v)>=6: put(n,'age_'+labs[1],v[3])
# 1-12 housing
for b in list(blocks(table_lines('1-12','2-1')) if False else []): pass
s=[i for i,l in enumerate(L) if re.match(r'^\s*1-12\s+各县',l)][1]
e=[i for i,l in enumerate(L) if re.match(r'^\s*2-1\s+全市',l) and i>s][0]
for n,v in rows(L[s:e]):
    if len(v)==3: put(n,'housing_m2_per_hh',v[2])
out=[]
for n,d in D.items():
    if n=='深圳市' or 'pop2020' not in d: continue
    a=lambda k: d.get('age_'+k,0)
    kids=a('0岁')+a('1-4岁')+a('5-9岁')+a('10-14岁')
    old60=sum(a(k) for k in ['60-64岁','65-69岁','70-74岁','75-79岁','80-84岁','85-89岁','90岁及以上'])
    old65=old60-a('60-64岁')
    agesum=a('合计')
    p=d['pop2020']
    out.append(dict(level='district' if n not in parent else 'street', district_zh=parent.get(n,n), name_zh=n,
        pop2020=int(p), households=int(d.get('households',0)), sex_ratio=d.get('sex_ratio'),
        age0_14=int(kids), age60p=int(old60), age65p=int(old65), age_total_check=int(agesum),
        pct0_14=round(100*kids/p,2), pct60p=round(100*old60/p,2), pct65p=round(100*old65/p,2),
        hukou_elsewhere=int(d.get('hukou_elsewhere',0)), pct_hukou_elsewhere=round(100*d.get('hukou_elsewhere',0)/p,2),
        hukou_out_province=int(d.get('hukou_out_province',0)), pct_out_province=round(100*d.get('hukou_out_province',0)/p,2),
        housing_m2_per_hh=d.get('housing_m2_per_hh')))
w=csv.DictWriter(open(sys.argv[2],'w',newline='',encoding='utf-8-sig'),fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(len(out),'rows')
