# collect directory churches (Catholic, 예장합동, Methodist) + OSM, filter, parse addresses
import csv,json,re,collections
W='/tmp/seoul/raw/'
GU=['종로구','중구','용산구','성동구','광진구','동대문구','중랑구','성북구','강북구','도봉구','노원구','은평구','서대문구','마포구','양천구','강서구','구로구','금천구','영등포구','동작구','관악구','서초구','강남구','송파구','강동구']
def parse(a):
    a=(a or '').replace('\xa0',' ').strip()
    pc=re.search(r'\((\d{5})\)|^(\d{5})\b',a); pc=(pc.group(1) or pc.group(2)) if pc else ''
    gu=next((g for g in GU if re.search(r'(서울[^ ]*\s+)'+g,a)),'')
    if not gu: gu=next((g for g in GU if ' '+g+' ' in ' '+a+' '),'')
    rest=a.split(gu,1)[1] if gu else a
    m=re.search(r'([가-힣0-9·\.]+(?:로|길)(?:\s?\d+(?:번)?(?:가|나|다)?길)?)\s*(지하\s?)?(\d+(?:-\d+)?)',rest)
    st=re.sub(r'\s','',m.group(1)) if m else ''; no=m.group(3) if m else ''
    dong=re.search(r'\(([가-힣0-9\.·]+동\d*가?)',a); dong=dong.group(1) if dong else ''
    home=bool(re.search(r'(아파트|빌라|맨션|타운|하이츠|빌리지|연립|오피스텔).{0,30}\d+\s*호',a)) and not re.search(r'상가|프라자|플라자|빌딩|오피스텔 ?\d*층',a)
    return dict(pc=pc,gu=gu,st=st,no=no,dong=dong,home=home)
C=[]
for r in csv.DictReader(open(W+'catholic_parishes_aos.csv')):
    C.append(dict(src='cath',id='aos-'+r['parish'],n=r['parish']+' 성당' if not r['parish'].endswith(')') else r['parish'],fam='Catholic',den='천주교 서울대교구',addr=re.sub(r'^\(\d{5}\)','',r['address']).strip(),raw=r['address'],web='',fd=''))
for x in json.load(open(W+'gapck_churches.json')):
    if '서울' not in (x['address'] or '')[:14]: continue
    C.append(dict(src='hap',id='hap-'+x['orgNo'],n=x['name'],fam='Presbyterian',den='대한예수교장로회(합동)',addr=re.sub(r'^\(\d{5}\)\s*|^\d{3}-\d{3}\s*','',x['address']).strip(),raw=x['address'],web=x['homepage'] or '',fd=''))
for r in csv.DictReader(open(W+'kmc_churches.csv')):
    if '서울' not in r['address'][:12] or r['name']=='소속없음': continue
    n=r['name'];n=n if n.endswith('교회') else n+'교회'
    C.append(dict(src='kmc',id='kmc-'+r['kmc_id'],n=n,fam='Methodist',den='기독교대한감리회',addr=re.sub(r'^\d{5}\s*','',r['address']).strip(),raw=r['address'],web=r['homepage'],fd=r['founded'][:4]))
for c in C: c.update(parse(c['raw']))
print(len(C),collections.Counter(c['src'] for c in C),'no gu',sum(not c['gu'] for c in C),'no street',sum(not c['st'] for c in C),'home',sum(c['home'] for c in C))
print([c['raw'] for c in C if not c['st']][:15])
print([c['raw'] for c in C if c['home']][:15])
json.dump(C,open('/tmp/seoul/dir_churches.json','w'),ensure_ascii=False)
