# clean the merged list: Wikidata is confirmation only; drop chapels, shrines, bell towers, side altars, institutional chapels
# that no church body lists, unnamed points, non-canonical groups; name blank points by family
import json,re,collections
W='/tmp/mo/'
D=json.load(open(W+'churches0.json'));C=D['cong']
SHRINE=re.compile(r'^(мини )?часовн|часовня$|^часовня|колокольн|звонниц|бывшая могила|поминальный дом|^придел|усыпальниц|памятн|крест$|поклонный',re.I)
INST=re.compile(r'больниц|госпитал|клиник|медицинск|хоспис|интернат|тюрьм|сизо|исправительн|колони[ия]|воинск|военн|кадетск|училищ|школ|гимнази|университет|институт|академи[ия]|миит|мифи|мгу|роддом|родильн|центр[а]? социальной|дом престарел|приют|богадельн|аэропорт|вокзал|психоневрол|при .*(больниц|госпитал|центре)',re.I)
NONCANON=re.compile(r'истинно-православн|катакомбн|рпац|автономн(ая|ой) церк|киевского патриархата',re.I)
drop=[];keep=[]
for c in C:
    n=c.get('n_mp') or c['n'] or c.get('n_dir') or ''
    one=len(c['srcs'])==1 or set(c['srcs'])<={'osm','wd'}
    body=bool(set(c['srcs'])&{'mp','bap','cat','sda'})
    if c['srcs']==['wd']: drop.append((n,'Wikidata only (many Wikidata items are churches that were demolished)'));continue
    if NONCANON.search(n): drop.append((n,'outside the recognised Orthodox churches'));continue
    if not body and SHRINE.search(n) and not re.search(r'храм-часовн|церковь-часовн',n,re.I): drop.append((n,'chapel, shrine, bell tower or memorial, not a congregation'));continue
    if not body and INST.search(n): drop.append((n,'hospital, prison, military, school, university or care-home chapel not listed by the diocese'));continue
    if not n and not c.get('g'): drop.append(('(no name)','OpenStreetMap point with no name or denomination'));continue
    if not n and c.get('bld') not in ('church','cathedral','temple'): drop.append(('(no name)','OpenStreetMap point with no name, not mapped as a church building'));continue
    if not c.get('g'):
        c['g']='R' if re.search(r'храм|церковь|собор',n,re.I) else 'X'
    keep.append(c)
print('kept',len(keep),'dropped',len(drop));print(collections.Counter(c['g'] for c in keep));print(collections.Counter(x[1] for x in drop))
for c in keep:
    if c['g'] not in ('R',): print(c['g'],c['n'] or c.get('n_dir'),'|',c['srcs'],'|',c.get('w',''))
json.dump(dict(cong=keep,drop=drop,excl=D['excl'],nog=D['nog'],mp_inactive=D['mp_inactive']),open(W+'churches1.json','w'),ensure_ascii=False,indent=0)
