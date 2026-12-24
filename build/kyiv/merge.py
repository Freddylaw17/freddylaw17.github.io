import json,re,math,collections,sys
sys.path.insert(0,'/tmp/ky/build');from translit import tr
W='/tmp/ky/'
R=[r for r in json.load(open(W+'recs1.json')) if r['la'] is not None]
NONC=re.compile(r'Свідк|Зал Царства|Kingdom Hall|мормон|Святих Останніх|Latter|Новоапостол|New Apostolic|«Державна»|Богородичн|Останнього заповіту|рідн(а|ої) віри|синагог|мечет|mosque|synagog|Krishna|Кришн|буддист|Хабад|Свидетел|Саєнтолог|Сайентолог|Scientolog|Ісуса Христа останніх днів|Єврейськ|Jewish|ОСББ|Бейт Шалом',re.I)
CHAPEL=re.compile(r'^\s*(Каплиц|Каплич|Часовн|Chapel)',re.I)
OFFICE=re.compile(r'Благочин|управлін|управлен|видавн|Headquarters|магазин|лавка|крамниц|іконописн|школа|семінар|семинар|академі|фонд|благодійн|благотвор|Карітас|Caritas|Паломни|паломни|канцеляр|Митрополі|Митрополи|радіо|телеканал|видання|журнал|Union of|Союз|Синод|Патріархі|Конференці|Правлінн|єпархі|епархи|Духовний центр|Резиденц|резиденц|Музей|музей|Будинок|будинок|корпус|Корпус|келії|Келії|дзвіниц|Дзвіниц|Брама|брама',re.I)
def bad(r):
    n=r['n'];s=r['src']
    if NONC.search(n) or NONC.search(r.get('den','')+r.get('rel','')): return 'nonmainstream'
    if r.get('den') in ('jehovahs_witness','mormon','new_apostolic'): return 'nonmainstream'
    if r.get('den') and r['den'] not in ('',) and r.get('src')=='osm' and r.get('den') not in DEN_OK: return 'den:'+r['den']
    if s in('osm','ov','wd') and CHAPEL.search(n): return 'chapel'
    if s in('osm','ov','wd') and OFFICE.search(n): return 'office'
    if s=='ov' and not n: return 'noname'
    return ''
DEN_OK={'orthodox','russian_orthodox','ukrainian_orthodox','ukrainian_orthodox_mp','baptist','evangelical','ukrainian_greek_catholic','pentecostal','roman_catholic','greek_catholic','lutheran','seventh_day_adventist','charismatic','protestant','constantinopolitan_orthodox','catholic','пятидесятники','armenian_apostolic','old_believers','presbyterian','methodist','anglican','reformed','christian','nazarene','salvation_army','church_of_christ','messianic_jewish','evangelical_christian'}
drop=collections.Counter();K=[]
for r in R:
    b=bad(r)
    if b: drop[b.split(':')[0]]+=1;r['drop']=b
    else: K.append(r)
print('dropped',drop,'kept',len(K))
# ---------- classify each record
DMAP={'ukrainian_orthodox':'O','russian_orthodox':'M','ukrainian_orthodox_mp':'M','orthodox':'O','constantinopolitan_orthodox':'E','armenian_apostolic':'E','old_believers':'E','baptist':'P','pentecostal':'T','пятидесятники':'T','charismatic':'T','evangelical':'V','evangelical_christian':'V','protestant':'V','presbyterian':'L','reformed':'L','lutheran':'L','methodist':'V','nazarene':'V','salvation_army':'V','church_of_christ':'V','messianic_jewish':'V','ukrainian_greek_catholic':'G','greek_catholic':'G','roman_catholic':'C','catholic':'C','seventh_day_adventist':'D','anglican':'A'}
NR=[(r'\bПЦУ\b|Православна церква України|Orthodox Church of Ukraine|\bOCU\b','U'),(r'\bУПЦ\s*\(?МП|\bМП\b|Московськ|Moscow Patriarchate|\bУПЦ\b(?!\s*КП)','M'),(r'^(Українська Православна Церква|Украинская Православная Церковь)$','M'),(r'УПЦ\s*КП|Київськ(ого|ий) патріархат','K'),
 (r'УГКЦ|греко-?катол|Greek[- ]Catholic|греко-катол','G'),(r'костел|костьол|костёл|римо-?катол|римско-?катол|Roman Catholic|кармел|капуцин|домінікан|францискан|салезіан|St\.? Nicholas Cathedral Kyiv','C'),
 (r'ЄХБ|ЕХБ|баптист|Baptist|євангельських християн-баптист','P'),(r"п.ятидесятн|пятидесятн|ХВЄ|ХВЕ|християн віри євангельської|христиан веры евангельской|повного Євангелія|полного Евангелия|харизмат|Нове покоління|Новое поколение|Посольство Боже|Embassy of God|Hillsong|Слово життя|Слово жизни|Скинія|Скиния|Tabernacle|Перемоги|Победа|Божа воля|Відродження|Возрождение|Pentecost|Vineyard|Вінярд|Life Church",'T'),
 (r'адвентист|Adventist|АСД','D'),(r'лютеран|Lutheran|Катерини|St\.? Catherine','L'),(r'реформат|Reformed|пресвітер|пресвитер|Presbyterian','L'),(r'англікан|Anglican|Christ Church Kyiv|St\.? Andrew.s Anglican','A'),
 (r'Армія Спасіння|Армия Спасения|Salvation Army|назарян|Nazarene|методист|Methodist|Церква Христа|Церковь Христа|Church of Christ|месіанськ|мессианск|Messianic|Євангельськ|Евангельск|Evangelical|Протестант|протестант|Біблійн|Библейск|Bible Church|Церква Христова|Церковь Христова','V'),
 (r'вірмен|армян|Armenian|старообряд|старовір|Old Believer|грузин|Georgian|копт|Coptic','E')]
ORTH=re.compile(r'Свято|Свят(ого|ої|их|ий|ителя|ої)|Св\.|свв\.|Пресвят|Богородиц|Богоматер|Божої Матері|Божией Матери|Божьей Матери|ікони|иконы|Миколи|Николая|Микола|Михаїл|Михаил|Георгі|Георгия|Покров|Успен|Успін|Іоанна|Иоанна|Апостол|Троїц|Троиц|Спаса|Спасо|Серафим|Ксені|Луки|мучени|мучени|преподобн|Володимир|Владимир|Ольги|Ольгин|Різдва|Рождества|Вознесін|Вознесен|Преображен|Воскресін|Воскресен|Благовіщен|Благовещен|Введен|Стрітен|Сретен|Покровськ|Андрія|Андрея|Пантелеймон|Варвар|Олексія|Алексия|Іллі|Илии|Тихона|Петра і Павла|Петра и Павла|Бориса і Гліба|страстотерп|Казанськ|Казанск|Почаївськ|Почаевск|Неопалим|Царствен|ікона|Ікона|собор|Собор|лавр|Лавр|монастир|монастыр|Монастир|Монастыр|Сав[иы]|Воздвиж|Андріїв|Андреевск|Ірин|Трьохсвят|Златоуст',re.I)
def cls(r):
    s=r['src'];n=r['n']+' '+r.get('op','')
    if s in('sda','bap'): return r['g'],'church body list'
    if s=='wiki':
        g=r['g']
        if g=='E' and 'Константинопол' in r.get('sec',''): g='E'
        if re.search(r'перейш\w* до ПЦУ|ПЦУ',r.get('note','')+' '+r.get('conf','')) and g=='M': g='U'
        return g,'Wikipedia list'
    if s=='osm' and r.get('den') in DMAP:
        g=DMAP[r['den']]
        if g in('O','U','M'):
            for rx,gg in NR[:3]:
                if re.search(rx,n): return ('O' if gg=='K' else gg),'name'
        return g,'OpenStreetMap denomination tag'
    if s=='wd':
        rel=r.get('rel','')
        if 'Orthodox Church of Ukraine' in rel: return 'U','Wikidata'
        if 'Moscow Patriarchate' in rel or 'Russian Orthodox' in rel: return 'M','Wikidata'
        if 'Greek Catholic' in rel: return 'G','Wikidata'
        if 'Catholicism' in rel: return 'C','Wikidata'
        if 'Orthodox' in rel: pass
    for rx,g in NR:
        if re.search(rx,n,re.I if g not in('U','M','K') else 0): return ('O' if g=='K' else g),'name'
    if s=='wd' and 'Orthodox' in r.get('rel',''): return 'O','Wikidata'
    if ORTH.search(r['n']): return 'O','name (saint or feast dedication)'
    if s=='ov' and r.get('cat') in('orthodox_church',): return 'O','listing category'
    return 'X',''
for r in K: r['g'],r['ev']=cls(r)
# ---------- cluster
def d(a,b): return math.hypot((a['la']-b['la'])*111200,(a['lo']-b['lo'])*71600)
def key(n):
    n=n.lower();n=re.sub(r'[^a-zа-яіїєґ ]',' ',n);n=re.sub(r'\b(храм|церква|церковь|собор|кафедральний|свято|святого|святої|святих|св|на|честь|в|у|і|и|м|київ|киев|kyiv|church|of|the|ікони|иконы|пресвятої|божої|матері)\b',' ',n)
    return set(w[:5] for w in n.split() if len(w)>2)
PRI={'wiki':0,'osm':1,'sda':2,'bap':2,'wd':3,'ov':4}
K.sort(key=lambda r:PRI[r['src']])
C=[]
for r in K:
    best=None;bd=1e9
    for c in C:
        dd=min(d(r,x) for x in c)
        if dd>250: continue
        kr=key(r['n']);kc=set().union(*[key(x['n']) for x in c])
        sim=len(kr&kc)>0
        fam=r['g']==c[0]['g'] or 'X' in (r['g'],c[0]['g']) or {r['g'],c[0]['g']}<= {'O','U','M'}
        if (dd<=40 and (fam or r['src']=='ov')) or (dd<=120 and sim and fam) or (dd<=250 and sim and len(kr&kc)>=2 and fam):
            if dd<bd: best,bd=c,dd
    if best is not None: best.append(r)
    else: C.append([r])
print('clusters',len(C))
GP=['wiki','sda','bap','osm','wd','ov']
out=[]
for c in C:
    srcs=sorted(set(x['src'] for x in c),key=GP.index)
    # family: highest-evidence record that is not X / O
    order=sorted(c,key=lambda x:({'church body list':0,'Wikipedia list':1,'OpenStreetMap denomination tag':2,'Wikidata':3,'name':4,'name (saint or feast dedication)':6,'listing category':7,'':9}[x['ev']],GP.index(x['src'])))
    g,ev=order[0]['g'],order[0]['ev']
    if g=='O':
        sp=[x for x in order if x['g'] in('U','M')]
        if sp: g,ev=sp[0]['g'],sp[0]['ev']
    if g=='X':
        sp=[x for x in order if x['g']!='X']
        if sp: g,ev=sp[0]['g'],sp[0]['ev']
    base=sorted(c,key=lambda x:{'osm':0,'wiki':1,'sda':2,'bap':2,'wd':3,'ov':4}[x['src']])[0]
    nm=next((x['n'] for x in sorted(c,key=lambda x:{'wiki':0,'osm':1,'sda':2,'bap':2,'wd':3,'ov':4}[x['src']]) if x['n']),'')
    en=next((x.get('en') for x in c if x.get('en')),'')
    adr=next((x['adr'] for x in sorted(c,key=lambda x:GP.index(x['src'])) if x.get('adr') and x['src']!='ov'),'')
    w=next((x['w'] for x in sorted(c,key=lambda x:GP.index(x['src'])) if x.get('w')),'')
    prec='building' if base['src']=='osm' else ('address' if base['src'] in('wiki','wd') else base.get('prec') or ('listing' if base['src']=='ov' else 'address'))
    wd=next((x['sid'] for x in c if x['src']=='wd'),'') or next((x.get('wd') for x in c if x.get('wd')),'')
    out.append(dict(ids=[x['src']+':'+x['sid'] for x in c],srcs=srcs,n=nm,en=en,g=g,ev=ev,la=base['la'],lo=base['lo'],adr=adr,w=w,prec=prec,wd=wd,
        ovonly=srcs==['ov'],conf=max([(x.get('conf') or 0) if x['src']=='ov' else 1 for x in c])))
# single-source Overture with weak confidence and no church word -> drop
CHW=re.compile(r'церк|храм|собор|костел|костьол|church|cathedral|парафі|приход|громад|община|монастир|монастыр|лавр|ЄХБ|ЕХБ|християн|христиан|євангел|евангел|адвентист|баптист|лютеран|катол|скинія|скиния|tabernacle|молитв',re.I)
fin=[o for o in out if not (o['ovonly'] and (o['conf']<0.5 or not CHW.search(o['n']))) and o['srcs']!=['wd']]
WEB=json.load(open(W+'webden.json'))
for o in fin:
    h=WEB.get(o['w'])
    if o['g']=='X' and h:
        n,g=h[0]
        if g!='T' and (n>=2 or g in 'PDLA'): o['g']=g;o['ev']='church website'
print('final',len(fin),collections.Counter(o['g'] for o in fin),'two+',sum(len(o['srcs'])>1 for o in fin))
print(collections.Counter(o['ev'] for o in fin))
json.dump(fin,open(W+'churches.json','w'),ensure_ascii=False)
json.dump([r for r in R if r.get('drop')],open(W+'dropped.json','w'),ensure_ascii=False)
