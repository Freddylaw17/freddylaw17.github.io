# Greater Cairo churches: OpenStreetMap + Overture Maps Places, mainstream only, inside the 445 shiakhas.
# Denomination or network read from OSM tag, then name (Arabic and English); Coptic Orthodox judged from Coptic dedications.
import json,pickle,re,collections,math,duckdb,sys
sys.path.insert(0,'/tmp/cai/build')
from ar import tr,ar as isar
from shapely.geometry import shape,Point
from shapely.ops import unary_union
W='/tmp/cai/work/';R='/tmp/cai/raw/'
o=pickle.load(open(W+'osm.pkl','rb'))
A=json.load(open(W+'areas.json'))['features'];AA=unary_union([shape(f['geometry']) for f in A]).buffer(0.0008)
def inA(la,lo): return la is not None and AA.contains(Point(lo,la))
def dist(a,b,c,d): return math.hypot((a-c)*111320,(b-d)*96500)
FAM=[['O','Coptic Orthodox','#8e3b2f'],['R','Other Orthodox (Greek, Armenian, Syriac and others)','#6d4c41'],['C','Catholic (Coptic, Latin and Eastern rites)','#b23a3a'],['P','Evangelical (Presbyterian, Synod of the Nile)','#1f63c6'],['E','Anglican (Episcopal)','#7d3c98'],['B','Brethren and Baptist','#d2691e'],['M','Methodist and Holiness','#0f7c86'],['T','Pentecostal and Apostolic','#c2185b'],['S','Seventh-day Adventist','#5d6d7e'],['I','Independent or not identified','#9aa0aa']]
BAD=re.compile(r"مسجد|جامع|زاوي[ةه]|مقام|ضريح|مرقد|خلو[ةه]|معهد|مدرس[ةه]|مدارس|حضان[ةه]|مستشفى|مستوصف|عياد[ةه]|صيدلي|مكتب[ةه]?\b|جمعي[ةه]|مؤسس[ةه]|خدم[ةه]|اجتماع|فريق|شباب|كورال|ترانيم|قنا[ةه]|راديو|ضياف[ةه]|قاع[ةه]|كلي[ةه]|لاهوت|مبادر[ةه]|مركز|نادي|نادى|حديق[ةه]|مزرع[ةه]|مقابر|مدفن|جبان[ةه]|مكتب|إدار[ةه]|ادار[ةه]|مطراني[ةه]|بطريركي[ةه]|أسقفي[ةه] (?!كنيس)|"
 r"شهود يهوه|المورمون|قديسي الأيام|كنيس[ةه] يهود|معبد|"
 r"mosque|masjid|masjed|jami|zawya|shrine|school|college|seminary|theolog|nursery|hospital|clinic|pharmac|book|library|office|association|foundation|ngo\b|charity|team|youth|choir|radio|channel|tv\b|guest ?house|hotel|hall\b|club|center|centre|cemetery|jehovah|mormon|latter.day|synagogue|temple|monastery of|patriarchate|diocese|bishopric|ministries? office|bible society|cafe|restaurant|shop|store",re.I)
CHR=re.compile(r"كنيس|كاتدرائي|بازيليك|بازليك|كابيلا|church|cathedral|basilica|chapel|[ée]glise|chiesa|kirche|kirk",re.I)
NET=[
 (r"اقباط الكاثوليك|الأقباط الكاثوليك|الاقباط الكاثوليك|للأقباط الكاثوليك|للاقباط الكاثوليك|coptic catholic","C","Coptic Catholic Church"),
 (r"الروم الكاثوليك|ملكي|melkite|greek catholic","C","Melkite Greek Catholic Church"),
 (r"موارن|ماروني|maronite","C","Maronite Catholic Church"),
 (r"الارمن الكاثوليك|الأرمن الكاثوليك|armenian catholic","C","Armenian Catholic Church"),
 (r"السريان الكاثوليك|syri?ac catholic","C","Syriac Catholic Church"),
 (r"كلدان|chaldean","C","Chaldean Catholic Church"),
 (r"اللاتين|للاتين|latin|franciscan|فرنسيسكان|الفرنسيسكان|[ée]glise|notre.dame|sacr[ée]|saint.joseph|st\.? joseph|j[ée]suit|يسوعي|سالزيان|salesian|dominican|دومينيكان|comboni|كمبوني|basilica|بازيليك|بازليك|ste?\.? th[ée]r[eè]se|تريز|chiesa|santa|sant['’]|del?\b","C","Catholic Church, Latin rite (Apostolic Vicariate of Alexandria)"),
 (r"كاثوليك|catholic|كاتوليك","C","Catholic Church (rite not given)"),
 (r"الروم الارثوذكس|الروم الأرثوذكس|greek orthodox|للروم|الروم|ελλην|ορθόδοξ","R","Greek Orthodox Patriarchate of Alexandria"),
 (r"الارمن|الأرمن|للارمن|للأرمن|armenian","R","Armenian Apostolic Church"),
 (r"السريان|syriac|syrian orthodox","R","Syriac Orthodox Church"),
 (r"روسي|russian orthodox","R","Russian Orthodox Church"),
 (r"اثيوبي|إثيوبي|ethiopian","R","Ethiopian Orthodox Tewahedo Church"),
 (r"الأسقفي|الاسقفي|انجليكان|أنجليكان|anglican|episcopal|all saints'? cathedral|st\.? michael.{0,20}heliopolis|jesus the light|st\.? andrew'?s? united","E","Episcopal/Anglican Diocese of Egypt"),
 (r"السبتيين|الادفنتست|الأدفنتست|السبتي|adventist|\bsda\b","S","Seventh-day Adventist Church"),
 (r"الاخو[ةه]|الإخو[ةه]|إخو[ةه]|اخو[ةه]|brethren","B","Brethren Church (Plymouth Brethren)"),
 (r"(?<!يوحنا )(?<!يوحنا ال)معمدان|(?<!john the )baptist","B","Baptist churches"),
 (r"ميثودس|methodist|metodist|free methods","M","Free Methodist Church of Egypt"),
 (r"نهض[ةه] القداس[ةه]|holiness","M","Holiness Revival Church (Nahdet El Qadasa)"),
 (r"ناصري|nazarene","M","Church of the Nazarene"),
 (r"جماع[ةه] الله|كنائس الله|assembl(y|ies) of god","T","Assemblies of God"),
 (r"كنيس[ةه] الله|church of god","T","Church of God (Egypt)"),
 (r"الخمسيني|pentecost","T","Pentecostal (network not identified)"),
 (r"الرسولي|apostolic","T","Apostolic Church of Egypt"),
 (r"\brccg\b|redeemed christian","T","Redeemed Christian Church of God"),
 (r"merso hiwot|mdhaniyalem|medhane ?alem","R","Ethiopian Orthodox Tewahedo Church"),
 (r"قصر الدوبار[ةه]|قصر الدبار[ةه]|kasr el dobara|qasr el d[oa]bara|[اإأآ]نجيلي|المشيخي|evangelical|presbyterian|angilia","P","Evangelical Church of Egypt (Synod of the Nile)"),
 (r"ارثوذكس|أرثوذكس|ارثوذوكس|أرثوذوكس|القبطي|coptic|orthodox","O","Coptic Orthodox Church"),
]
NETC=[(re.compile(a,re.I),b,c) for a,b,c in NET]
DEN={'orthodox':'O','coptic_orthodox':'O','coptic':'O','catholic':'C','roman_catholic':'C','maronite':'C','armenian_catholic':'C','coptic_catholic':'C','melkite':'C','greek_orthodox':'R','armenian_apostolic':'R','syriac_orthodox':'R','evangelical':'P','evangelical_church':'P','presbyterian':'P','protestant':'P','anglican':'E','baptist':'B','pentecostal':'T','adventist':'S','seventh_day_adventist':'S','methodist':'M'}
DNET={'O':'Coptic Orthodox Church','C':'Catholic Church (rite not given)','R':'Greek Orthodox Patriarchate of Alexandria','P':'Evangelical Church of Egypt (Synod of the Nile)','E':'Episcopal/Anglican Diocese of Egypt','B':'Baptist churches','T':'Pentecostal (network not identified)','S':'Seventh-day Adventist Church','M':'Free Methodist Church of Egypt'}
DNETX={'maronite':'Maronite Catholic Church','armenian_catholic':'Armenian Catholic Church','coptic_catholic':'Coptic Catholic Church','melkite':'Melkite Greek Catholic Church','armenian_apostolic':'Armenian Apostolic Church','syriac_orthodox':'Syriac Orthodox Church'}
COPT=r"st\.? ?mary|saint mary|st\.? ?georg|georgious|saint georg|menas|athanas|philopat|abu ?saf[ie]n|abo ?se?f[ae]in|karas|hanging church|cave church|mu.?all?aqa|ma.?l[aq]a church|marqsia|markosia|marcosia|mari ?w?y?o?u?h?n?a|st\.? john|st\.? paul|st\.? michael|saint michael|sama.?i|bashnona|abanoub|mercurius|ruweis|reweis|barsoum|أطنازيوس|اطنازيوس|السمائي|المعلق|ماري ?يوحنا|ماريوحنا|ماربولس|بشنون|المرقسي|ابو سفين|أبو سفين|رؤ?ا?ساء الملائكة|انبا|أنبا|الانبا|الأنبا|ابو ?سيفين|ابى ?سيفين|ابي ?سيفين|أبي ?سيفين|البابا|كيرلس|شنود|بيشو|برسوم|رويس|ابرام|إبرام|أبرآم|دميان|مار ?جرجس|ماري ?جرجس|مار ?مرقس|مار ?مينا|مارمينا|ابانوب|أبانوب|ابسخيرون|بقطر|تادرس|مرقوريوس|فلوباتير|ابسادة|ابو ?نفر|ابى ?نفر|كاراس|سمعان الخراز|يسطس|موسى الاسود|موسى الأسود|العذراء|العدرا|العذرا|ام النور|أم النور|الملاك|رئيس الملائكة|مارينا|بربار|يوليان|ارسانيوس|ساويرس|هرمينا|ابو ?فام|تكلا|الشهيد|الشهيدة|القديس|القديسة|anba|abu ?sefein|mar ?girgis|mari ?girgis|mary ?girgis|st\.? mina|mar ?mina|kyrillos|shenouda|bishoy|demiana|abanoub|virgin mary|archangel|st\.? mark|mar ?mar?kos|mary marcus|st\.? george|mar ?morcos"
SAINTS=[(r"(?:السيد[ةه] )?(?:العذراء|العذرا|العدرا)(?: مريم)?|ام النور|أم النور","Virgin Mary"),(r"مار ?جرجس|ماري ?جرجس|جاورجيوس|ماري جرجس","St George"),(r"مار ?مرقس|مرقس الرسول","St Mark"),(r"مار ?مينا","St Mina"),(r"(?:ابو|أبو|ابي|أبي|ابى|أبى) ?سيفين|مرقوريوس","St Mercurius (Abu Sefein)"),
 (r"ميخائيل","Archangel Michael"),(r"غبريال|جبرائيل","Archangel Gabriel"),(r"رافائيل|روفائيل","Archangel Raphael"),(r"سوريال","Archangel Suriel"),(r"(?:الانبا|الأنبا) انطونيوس|(?:الانبا|الأنبا) أنطونيوس|انطونيوس الكبير","St Antony the Great"),(r"(?:الانبا|الأنبا) بولا","St Paul the Hermit"),(r"بيشو[يى]","St Bishoy"),
 (r"البابا شنود[ةه]","Pope Shenouda III"),(r"شنود[ةه]","St Shenouda"),(r"البابا كيرلس|كيرلس السادس","Pope Kyrillos VI"),(r"كيرلس","St Cyril"),(r"برسوم","St Barsoum the Naked"),(r"رويس","St Ruweis"),(r"ابرام|إبرام|أبرآم|ابرآم","St Abraam"),(r"موسى (?:الاسود|الأسود)","St Moses the Black"),(r"مكاريوس|ابو مقار|أبو مقار","St Macarius"),(r"صموئيل","St Samuel"),(r"باخوميوس","St Pachomius"),
 (r"دميان[ةه]","St Demiana"),(r"مارينا","St Marina"),(r"بربار[ةه]","St Barbara"),(r"بقطر|فيكتور","St Victor"),(r"ابانوب|أبانوب","St Abanoub"),(r"تادرس","St Theodore"),(r"يوحنا الحبيب|يوحنا الإنجيلي","St John the Beloved"),(r"يوحنا المعمدان","St John the Baptist"),(r"بطرس و ?بولس|بطرس وبولس|الرسولين","Sts Peter and Paul"),(r"بولس","St Paul"),(r"بطرس","St Peter"),
 (r"يوسف","St Joseph"),(r"اسطفانوس|استفانوس|إستفانوس","St Stephen"),(r"التجلي","the Transfiguration"),(r"قلب يسوع|القلب الأقدس|القلب الاقدس","the Sacred Heart"),(r"الثالوث","the Holy Trinity"),(r"العائل[ةه] المقدس[ةه]","the Holy Family"),(r"المخلص","Christ the Saviour"),(r"كاترين","St Catherine"),(r"تريز|تيريز","St Therese"),(r"فرنسيس","St Francis"),(r"نيقولاوس","St Nicholas"),(r"اثناسيوس|أثناسيوس","St Athanasius"),
 (r"يسطس","St Justus"),(r"تيموثاوس","St Timothy"),(r"بشنون[ةه]","St Bashnouna"),(r"ابسخيرون","St Abaskhiron"),(r"فلوباتير","St Philopater"),(r"كاراس","St Karas"),(r"سمعان","St Simon"),(r"ارسانيوس","St Arsenius"),(r"تكلا","St Takla"),(r"ساويرس","St Severus"),(r"ابو ?نفر|ابى ?نفر|أبي ?نفر","St Onuphrius"),(r"هرمينا","St Hermina"),(r"يوليان[ةه]","St Juliana"),(r"سرجيوس","Sts Sergius and Bacchus"),(r"المغار[ةه]","the Holy Family Cave"),(r"القيام[ةه]","the Resurrection"),(r"الصليب","the Holy Cross"),(r"الشهداء","the Martyrs"),(r"الرسل","the Apostles")]
SAINTC=[(re.compile(a),b) for a,b in SAINTS]
def church_en(a,g=''):
    s=re.sub(r'[\u064b-\u0652\u0640]','',a)
    found=[];pos=[]
    for rx,en in SAINTC:
        for m in rx.finditer(s):
            if any(p0<=m.start()<p1 or m.start()<=p0<m.end() for p0,p1 in pos): continue
            pos.append((m.start(),m.end()));found.append((m.start(),en));break
    found.sort();names=[e for _,e in found]
    if 'St Paul' in names and 'Sts Peter and Paul' in names: names.remove('St Paul')
    kind='Cathedral' if re.search('كاتدرائي',s) else ('Basilica' if re.search('بازي?ليك',s) else 'Church')
    # place after "ب" (at/in) or after the dedication
    place=''
    s=re.sub(r'\sب(?=ال|[إأا])',' في ',s)
    m=re.search(r'\s(?:في |فى )(\S+(?:\s+\S+){0,2})\s*$',s)
    if m and not any(rx.search(m.group(1)) for rx,_ in SAINTC): place=tr(m.group(1))
    if not names:
        net=[w for w in tr(s).split() if w not in ('Church','Cathedral')]
        base=' '.join(net)
        return (base+' '+kind).strip() if base else ''
    if len(names)>3: names=names[:3]
    nm=(', '.join(names[:-1])+' and '+names[-1]) if len(names)>1 else names[0]
    out=nm+' '+kind
    if place: out+=', '+place
    return out
def classify(n,na,den=''):
    s=n+' '+na
    for rx,f,net in NETC:
        if rx.search(s): return f,net,'name'
    if den.startswith('ov_'):
        if re.search(COPT,s,re.I): return 'O','Coptic Orthodox Church (judged from its Coptic dedication)','saint'
        den=den[3:]
    d=DEN.get(den)
    if d: return d,DNETX.get(den,DNET[d]),'osm'
    if re.search(COPT,s,re.I): return 'O','Coptic Orthodox Church (judged from its Coptic dedication)','saint'
    return 'I','',''
cands=[]
def add(src,i,nm,la,lo,den='',w='',a='',conf=1.0,en=''):
    if not inA(la,lo): return
    nm=re.sub(r'\s+',' ',(nm or '')).strip(' -|/,.')
    en=re.sub(r'\s+',' ',(en or '')).strip()
    if not nm and not en:
        if src!='s' or not den: return
        nm={'O':'Unnamed Coptic Orthodox church','C':'Unnamed Catholic church'}.get(DEN.get(den.replace('ov_',''),''),'Unnamed church');en=nm
    nm=re.sub(r'(الصفح[ةه] الرسمي[ةه]|الصفحه الرسميه)\s*(ل|-)?\s*','',nm).strip(' -_|')
    full=nm+' '+en
    if BAD.search(full): return
    if re.search(r'التربي[ةه] الكنسي[ةه]|كنائس|churches\b|قبل الكنيس|بعد الكنيس|بجوار الكنيس|امام الكنيس|أمام الكنيس|خلف الكنيس|شارع الكنيس',full,re.I): return
    if not CHR.search(full) and not (src=='s' and (den or 'كنيس' in full)): 
        if not (src=='s' and re.search(COPT,full,re.I)): return
    # split Arabic and Latin parts
    parts=re.split(r'\s*(?:\||–|—| - |/|\(|\))\s*',nm)
    lat=' '.join(p for p in parts if p and not isar(p) and re.search('[A-Za-z]{3}',p)).strip()
    arb=' '.join(p for p in parts if isar(p)).strip()
    if isar(nm) and not arb: arb=nm
    if arb and re.search(r'[A-Za-z]{3}',arb) and not lat:
        lat=' '.join(w for w in arb.split() if not isar(w)).strip();arb=' '.join(w for w in arb.split() if isar(w))
    if en and not isar(en): lat=en
    lat=re.sub(r'\bMary (Girgis|Gerges|Morcos|Marcus|Mina|Mena)\b',r'Mar \1',lat)
    tl=0
    if not lat or len(lat)<5 or lat.lower() in ('church','cathedral','chapel'):
        if not arb: return
        lat=church_en(arb);tl=1
        if not lat: return
    lat=re.sub(r'\s+',' ',lat).strip(' ,.-_/');lat=lat[:1].upper()+lat[1:]
    if len(lat)>90: lat=lat[:88].rsplit(' ',1)[0]
    cands.append(dict(src=src,id=i,n=lat,na=arb,tl=tl,la=la,lo=lo,den=den,w=w,a=a,conf=conf))
for typ,i,la,lo,t in o['pow']+o['bchurch']:
    if la is None: continue
    rel=t.get('religion')
    if rel and rel!='christian': continue
    add('s',typ[0]+str(i),t.get('name') or t.get('name:ar') or '',la,lo,(t.get('denomination') or '').lower().replace(' ','_'),t.get('website') or t.get('contact:website') or '',t.get('addr:street',''),1.0,t.get('name:en') or '')
ov=duckdb.connect().execute("select id,name,cat,basic_category,confidence,websites,addresses,lat,lon,operating_status from '"+R+"ov_cai.parquet'").fetchall()
nov=0
for i,n,cat,bc,conf,web,adr,la,lo,st in ov:
    if conf is None or (st and st!='open'): continue
    if conf<0.45 and not (conf>=0.3 and re.search(r'كنيس|كاتدرائي|church|cathedral',n or '',re.I)): continue
    if cat and re.search('muslim|jehovah|mormon|latter|hindu|buddh|sikh|jewish|school|hospital|store|shop|service|venue|library|pharmac|care|educat|government|manufact|company|fabricat',cat or ''): continue
    if bc not in ('christian_place_of_worship','religious_organization','place_of_worship',None): continue
    if bc=='religious_organization' and conf<0.55: continue
    a=(adr[0]['freeform'] if adr and adr[0] and adr[0].get('freeform') else '') or ''
    den={'roman_catholic_place_of_worship':'catholic','pentecostal_place_of_worship':'pentecostal','anglican_or_episcopal_place_of_worship':'anglican','protestant_place_of_worship':'protestant','baptist_place_of_worship':'baptist'}.get(cat,'')
    den='ov_'+den if den else ''
    if den=='ov_catholic' and re.search(r'ارثوذ|أرثوذ|orthodox|ارمن|أرمن',n or '',re.I): den=''
    add('o','ov:'+i,n,la,lo,den,(web[0] if web else ''),a,conf);nov+=1
print('candidates',collections.Counter(c['src'] for c in cands))
STOP={'church','st','saint','of','the','and','cathedral','orthodox','coptic','cairo','egypt','giza','great','martyr','holy','el','al','mar','anba','virgin','mary','archangel'}
def toks(n): return set(w for w in re.findall(r'[a-z]+',(n or '').lower()) if w not in STOP and len(w)>2)
def atoks(n): return set(w for w in re.findall(r'[\u0621-\u064a]+',(n or '')) if len(w)>2 and w not in ('كنيسة','كنيسه','الكنيسة','السيدة','السيده','العذراء','مريم','الشهيد','العظيم','القديس','والشهيد','الأنبا','الانبا','مار'))
cands.sort(key=lambda c:(0 if c['src']=='s' else 1,-c['conf']))
kept=[]
for c in cands:
    dup=None;tc=toks(c['n']);ta=atoks(c['na'])
    for d in kept:
        dd=dist(c['la'],c['lo'],d['la'],d['lo'])
        if dd>1500: continue
        td=toks(d['n']);tda=atoks(d['na'])
        same_ded=church_en(c['na']).split(',')[0]==church_en(d['na']).split(',')[0] if c['na'] and d['na'] else False
        if dd<1500 and c['n'].lower()==d['n'].lower() and not c['n'].lower().startswith('unnamed'): dup=d;break
        if (dd<120 and ((tc&td) or (ta&tda) or same_ded)) or (same_ded and dd<250) or dd<20:
            dup=d;break
    if dup:
        for k in ('w','a','na','den'):
            if not dup[k] and c[k]: dup[k]=c[k]
        if dup['tl'] and not c['tl']: dup['n']=c['n'];dup['tl']=0
        dup.setdefault('also',[]).append(c['id']);continue
    kept.append(c)
print('after dedupe',len(kept),collections.Counter(c['src'] for c in kept))
out=[]
for c in kept:
    g,net,how=classify(c['n'],c['na'],c['den'])
    out.append(dict(n=c['n'],na=c['na'],tl=c['tl'],g=g,net=net,how=how,ti=c['src'],la=c['la'],lo=c['lo'],p='building' if c['src']=='s' else 'listed',ev=c['id'],w=c['w'],a=c['a'],conf=round(c['conf'],2),also=c.get('also',[])))
print('total',len(out),collections.Counter(r['g'] for r in out),collections.Counter(r['how'] for r in out))
print(collections.Counter(r['net'] for r in out).most_common(40))
json.dump(out,open(W+'churches.json','w'),indent=0,ensure_ascii=False)
json.dump(FAM,open(W+'fam.json','w'))
