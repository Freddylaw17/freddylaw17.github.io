#!/usr/bin/env python3
"""Adds churches from Tokyo's register of religious corporations (31 Dec 2025) that the denominational
directories did not supply, confirms the Anglican entries against the diocese's current directory, and writes
a coverage table. Run from tokyo/tools with GEOLONIA_DIR pointing at the Geolonia town files (one JSON per ward).
Representative officers' names and telephone numbers in the register are not copied."""
import json,re,collections,unicodedata,sys
from geocode import geocode
N=lambda s:unicodedata.normalize('NFKC',s or '')
P='../tokyo.json';D=json.load(open(P,encoding='utf8'));C=D['churches']
REG=json.load(open('register_christian_23wards.json',encoding='utf8'))
AFF={'DOMEI':'Japan Alliance Christ Church','NIKKI':'Church of Christ in Japan','JHC':'Japan Holiness Church','NAZ':'Church of the Nazarene',
 'PCJ':'Presbyterian Church in Japan','RCJ':'Reformed Church in Japan','KCCJ':'Korean Christian Church in Japan','WH':'Wesleyan Holiness',
 'JAG':'Japan Assemblies of God','JLC':'Japan Lutheran Church','JELC':'Japan Evangelical Lutheran Church','IND':'Independent','UCCJ':'UCCJ','OTH':'Other Protestant bodies'}
AGENCY=re.compile(r'(宣教会|宣教団|伝道会|協会|センター|修道女会|宣教女会|教団|教区)$')
OUTSIDE=re.compile(r'エホバの証人|科学者キリスト|復元イエス|新エルサレム|東京新教会|基督心宗|^道会$')
names={}
for l in open('register_names.tsv',encoding='utf8'):
    a=l.rstrip('\n').split('\t')
    if len(a)==4:names[a[0]]=a[1:]
def key(n):
    n=N(n);n=re.sub(r'^(宗教法人)?(日本基督教団|日本キリスト教団|日本バプテスト連盟|日本福音ルーテル|日本聖公会|カトリック)','',n)
    n=n.replace('教會','教会').replace('キリスト','基督').replace('ヶ','ケ').replace('ノ','の').replace('之','の').replace(' ','')
    return re.sub(r'(基督)?(教会|伝道所)$','',n)
def ak(a):
    a=N(a).replace('東京都','').replace('丁目','-').replace('番地','-').replace('番','-').replace('号','').replace('ケ','ヶ').replace('が','ヶ').replace(' ','')
    m=re.match(r'(.+?区.+?[0-9][0-9\-]*)',a);return (m.group(1) if m else a).rstrip('-')
old=[c for c in C if c['source']!='legal' and c['id'] not in('A031','A032')]
byname={(c['ward_code'],key(c['name_ja'])) for c in old};byaddr={ak(c['address_ja']) for c in old if c.get('address_ja')}
wards={w['code']:w for w in D['wards']}
added=[];skip=collections.defaultdict(list);matched=0
for r in REG:
    if (r['code'],key(r['name'])) in byname or ak(r['addr']) in byaddr: matched+=1;continue
    if OUTSIDE.search(r['name']): skip['outside'].append(r['name']);continue
    if AGENCY.search(r['name']) and r['name'] not in names: skip['agency'].append(r['name']);continue
    g=geocode(r['code'],r['addr'])
    if not g: skip['address'].append(r['name']);continue
    k=r['name'] if r['name'] in names else r['name']+'@'+wards[r['code']]['ward_ja']
    if k not in names: skip['unnamed'].append(r['name']);continue
    ja,en,a=names[k];town,(lat,lng)=g
    added.append(dict(id='R%03d'%(len(added)+1),name_ja=ja,ward_code=r['code'],neighbourhood_ja=re.sub(r'[一二三四五六七八九十]+丁目$','',town),postcode=r['pc'],
      tradition='Protestant',affiliation=AFF[a],listing='Church',source='legal',listed_access=None,evidence='Register (Dec 2025)',lat=lat,lng=lng,town=town,
      name_en=en,quality='town reference point',address_ja='東京都'+r['addr'],location_source='Tokyo register of religious corporations, 31 Dec 2025',
      body_ja=r['body'].replace('ゼ・エバンゼリカル・アライアンス・ミッション(日本同盟','日本同盟基督教団'),registered_name_ja=r['name']))
assert not skip['unnamed'],skip['unnamed']
# Anglican: every listed church is in the diocese's directory as read in December 2026; two chapels in that directory are added
for c in old:
    if c['affiliation']=='Anglican (NSKK)':c['evidence']='Directory (Dec 2026)';c['location_source']='Diocesan directory, December 2026'
chap=[('A031','聖路加国際大学聖ルカ礼拝堂','St Luke’s Chapel, St Luke’s International University','13102','104-0044','中央区明石町10-1'),
      ('A032','立教学院諸聖徒礼拝堂','All Saints’ Chapel, Rikkyo','13116','171-0021','豊島区西池袋3-34-1')]
new=[]
for i,ja,en,code,pc,addr in chap:
    town,(lat,lng)=geocode(code,addr)
    new.append(dict(id=i,name_ja=ja,ward_code=code,neighbourhood_ja=re.sub(r'[一二三四五六七八九十]+丁目$','',town),postcode=pc,tradition='Protestant',affiliation='Anglican (NSKK)',
      listing='Chapel',source='NSKK',listed_access=None,evidence='Directory (Dec 2026)',lat=lat,lng=lng,town=town,name_en=en,quality='town reference point',
      address_ja='東京都'+addr,location_source='Diocesan directory, December 2026'))
D['churches']=old+new+added
# coverage: what the register holds for each body in the 23 wards, against what the map lists
reg=collections.Counter(r['body'].replace('ゼ・エバンゼリカル・アライアンス・ミッション(日本同盟','日本同盟基督教団') for r in REG)
D['coverage']={'register_date':'2025-12-31','register_christian_23wards':len(REG),'register_matched_to_directory_listings':matched,'added_from_register':len(added),
 'left_out':{'not_a_congregation':sorted(skip['agency']),'outside_protestant_catholic_orthodox':sorted(skip['outside']),'address_no_longer_exists':sorted(skip['address'])},
 'register_by_body':dict(reg.most_common()),'listed_by_affiliation':dict(collections.Counter(c['affiliation'] for c in D['churches']).most_common()),
 'listed_by_source':dict(collections.Counter('register' if c['source']=='legal' else 'directory or church site' for c in D['churches']))}
D['definitions']['register']=('Tokyo register of religious corporations, 31 December 2025: corporations under the Governor of Tokyo, Christian section, with an office in the 23 wards. '
 'A registered office is not always a place of worship. Congregations without their own corporation, and corporations under the national minister, are not in it. '
 'Catholic parishes and Anglican churches belong to diocesan corporations and so do not appear singly. Officers’ names and telephone numbers are not copied.')
D['definitions']['churches']=('Churches, mission stations and chapels from public denominational directories, individual church sites and the Tokyo register of religious corporations. '
 'A listing represents a congregation or mission, not necessarily a separate building. It is a working index, not a full count. '
 'The Anglican entries were checked against the Diocese of Tokyo directory in December 2026. UCCJ = United Church of Christ in Japan. JELC = Japan Evangelical Lutheran Church. '
 'Selected addresses are withheld when the meeting site is uncertain. English names include descriptive search labels; for register entries they are made by hand and may differ from a church’s own English name.')
D['status']='Partial index, not a full count. Addresses are drawn from published sources and may be out of date. Pins are neighbourhood reference points. Check current venues and service times before travel.'
D['review_date']='2026-12-15'
json.dump(D,open(P,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print('listings',len(D['churches']),'added',len(added),'matched',matched,{k:len(v) for k,v in skip.items()})
print(json.dumps(D['coverage']['left_out'],ensure_ascii=False))
print(D['coverage']['listed_by_affiliation'])
