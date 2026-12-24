# Addis Ababa churches: OpenStreetMap + Overture Maps Places, mainstream only, inside the 116 woredas.
import json,pickle,re,collections,math,duckdb,sys
sys.path.insert(0,'/tmp/aa/build')
from translit import tr,eth
from shapely.geometry import shape,Point
from shapely.ops import unary_union
W='/tmp/aa/work/';R='/tmp/aa/raw/'
o=pickle.load(open(W+'osm.pkl','rb'))
A=json.load(open(W+'areas.json'))['features'];AA=unary_union([shape(f['geometry']) for f in A]).buffer(0.0008)
def inA(la,lo): return la is not None and AA.contains(Point(lo,la))
def dist(a,b,c,d): return math.hypot((a-c)*110600,(b-d)*109300)
FAM=[['O','Ethiopian Orthodox Tewahedo','#8e3b2f'],['R','Other Orthodox (Greek, Armenian, Coptic and others)','#6d4c41'],['C','Catholic','#b23a3a'],['L','Lutheran (Mekane Yesus) and other Lutheran','#0f7c86'],['K','Kale Heywet and other Evangelical','#1f63c6'],['M','Mennonite (Meserete Kristos)','#2e8b57'],['B','Baptist and Brethren','#d2691e'],['T','Pentecostal and Charismatic','#c2185b'],['E','Anglican','#7d3c98'],['S','Seventh-day Adventist','#5d6d7e'],['I','Independent or not identified','#9aa0aa']]
# ---------- exclusions: non-Christian, non-mainstream (incl. Oneness "Jesus only" bodies), not a congregation
BAD=re.compile(r"jehovah|kingdom hall|latter.day|mormon|new apostolic|christian science|unification|oneness|jesus only|united pentecostal|^apostolic church\b(?!.*(reformation|faith))|apostolic church of ethiopia|ሐዋርያት ቤተ|ሐዋርያዊት|hawariyat|mosque|masjid|mesjid|mesgid|መስጊድ|መስጂድ|መስጅድ|islam|muslim|ሙስሊም|synagogue|bahai|baha.i|hindu|buddh|sikh|"
 r"sunday school|ሰንበት ት|ሰ/ት/ቤት|ሰ/ት|youth|ወጣቶች|\btv\b|television|media|radio|studio|mezmur|መዝሙር|choir|seminary|theolog|college|school|academy|university|institute|ትምህርት ቤት|"
 r"office|council|convention|secretariat|head ?quarter|national office|supreme|commission|association|\bngo\b|foundation|relief|development|aid\b|hospital|clinic|pharmac|shop|store|book|printing|hotel|cafe|restaurant|"
 r"sisters|brothers|congregation of (the )?(sisters|brothers)|missionaries of|frair|friary|convent|monastery of the|novitiate|clergy|ቤተ ክህነት|ሀገረ ስብከት|synod|diocese|eparchy|archeparchy|"
 r"^prophet|prophet [a-z]+ [a-z]+$|^apostle|evangelist [a-z]|ministry of|ministries? office|crusade|everyhome|campus|students?|ስብከተ ወንጌል|አገልግሎት|fellowship(?!.*church)|bible study|prayer (group|house|mountain)|ጸሎት ቤት|"
 r"cemetery|መቃብር|online|facebook|telegram|tiktok|youtube|channel|page|\bmk\b|ማኅበረ(?!.*(ገዳም|ቤተ))|mahibere|ማህበር|mahber|ጽዋ|tsewa|sbc|ሰ\.ት",re.I)
CHR=re.compile(r"church|chapel|cathedral|parish|basilica|assembl|tabernacle|sanctuary|ministr|gospel|evangel|mekane|kale ?h[ie]y?w[eo]t|meserete|mulu ?w[eo]ngel|full gospel|hiwot berhan|hiwet birhan|emnet|genet|kidus|qidus|st\.? |saint|mariam|maryam|mika.?el|michael|giorgis|georg|gebr[ie]el|gabriel|medhan|selassie|silasse|selase|trinity|kidane|yohannes|tekle|kirkos|urael|raguel|lideta|kuskuam|rufael|amanuel|emmanuel|markos|petros|paulos|tsadkane|debre|abo\b|abune|orthodox|catholic|lutheran|baptist|brethren|adventist|pentecost|apostolic|anglican|presbyterian|mennonite|christ|jesus|yesus|\bgod\b|glory|grace|faith|zion|tsion|bethel|beth|calvary|revival|salvation|redemption|holy|ቤተ ?ክርስ|ቤ/ክ|ማርያም|ሚካኤል|ጊዮርጊስ|ገብርኤል|መድ[ኃሃሀኀሐ]|ሥላሴ|ስላሴ|ኪዳነ|ዮሐንስ|ዮሃንስ|ተክለ|ቂርቆስ|ኡራኤል|ዑራኤል|ራጉኤል|ልደታ|ቁስቋም|ሩፋኤል|አማኑኤል|ማርቆስ|ጴጥሮስ|ጻድቃኔ|ፃድቃኔ|ቅዱስ|ቅድስት|ደብረ|አቦ|አቡነ|ኦርቶዶክስ|ካቶሊክ|ወንጌል|መካነ|ቃለ|መሠረተ|መሰረተ|ገነት|እምነት|ቤዛ|ኢየሱስ|ክርስቶስ|ካቴድራል",re.I)
SAINT=r"kidus|qidus|\bst\.? |saint|mariam|maryam|mika.?el|michael|giorgis|georg|gebr[ie]el|gabriel|medhan|selassie|silasse|selase|silase|gebreal|mihret|mehret|kidane|yohannes|tekle|kirkos|urael|raguel|lideta|kuskuam|rufael|markos|petros|paulos|tsadkane|debre|\babo\b|abune|hanna|fanuel|samuel|yared|elias|ማርያም|ሚካኤል|ጊዮርጊስ|ገብርኤል|መድ[ኃሃሀኀሐ]|ሥላሴ|ስላሴ|ኪዳነ|ዮሐንስ|ዮሃንስ|ተክለ|ቂርቆስ|ኡራኤል|ዑራኤል|ራጉኤል|ልደታ|ቁስቋም|ሩፋኤል|ማርቆስ|ጴጥሮስ|ጻድቃኔ|ፃድቃኔ|ቅዱስ|ቅድስት|ደብረ|አቦ|አቡነ|ሐና|ያሬድ"
NET=[
 (r"mekan[ae] ?(e?y[e]?sus|jesus)|mekaneyesus|መካነ ?ኢየሱስ|\beecmy\b|evangelical church mekane","L","Ethiopian Evangelical Church Mekane Yesus (EECMY)"),
 (r"lutheran|kreuzkirche|evangelische","L","Lutheran (other)"),
 (r"kale ?h[ie]y?w[eo]t|kalehiwot|kale hiwot|ቃለ ?[ሕህ]ይወት|\bekhc\b","K","Ethiopian Kale Heywet Church"),
 (r"\bmeserete|\bmesrete|\bmkc\b|m\.k\.c|መ[ሠሰ]ረተ ?[ክከ]ርስቶስ","M","Meserete Kristos Church (Mennonite)"),
 (r"full gosp|mulu ?w[eo]u?n?gel|ሙሉ ?ወንጌል","T","Ethiopian Full Gospel Believers' Church"),
 (r"hiwo?e?t (berhan|birhan)|[ሕህ]ይወት ብርሃን","T","Hiwot Berhan Church"),
 (r"genet|guenet|ገነት(?! ቅዱስ)","T","Ethiopian Genet Church"),
 (r"emnet ?kristos|እምነት ክርስቶስ","T","Emnet Kristos Church"),
 (r"assembl(y|ies) of god|\bag\b|ጉባኤ እግዚአብሔር","T","Assemblies of God (Ethiopia)"),
 (r"apostolic faith mission|\bafm\b","T","Apostolic Faith Mission"),
 (r"zetseat|ዘጸአት","T","Zetseat Apostolic Reformation Church"),
 (r"beza international|ቤዛ ኢንተርናሽናል","T","Beza International Church"),
 (r"emmanuel united|አማኑኤል ህብረት","T","Emmanuel United Church"),
 (r"gospel light|ወንጌል ብርሃን","K","Gospel Light Church"),
 (r"winners|living faith","T","Living Faith Church Worldwide (Winners)"),
 (r"christ embassy|loveworld","T","Christ Embassy"),(r"deeper life","T","Deeper Christian Life Ministry"),(r"\brccg\b|redeemed christian","T","Redeemed Christian Church of God"),
 (r"foursquare","T","Foursquare Gospel Church"),(r"church of god","T","Church of God"),
 (r"baptist|መጥመቅ","B","Baptist churches"),(r"brethe?re?n|ወንድማማች","B","Brethren churches"),
 (r"adventist|\bsda\b|አድቬንቲስት|7ተኛ ቀን|ሰባተኛ ቀን","S","Seventh-day Adventist Church"),
 (r"anglican|episcopal|st\.? matthew.?s","E","Anglican Church (Diocese of the Horn of Africa)"),
 (r"presbyterian|ፕሪስቢቴሪያን|reformed(?! fellowship)","K","Presbyterian and Reformed"),
 (r"greek orthodox|ግሪክ","R","Greek Orthodox Patriarchate of Alexandria"),(r"armenian|አርመን","R","Armenian Apostolic Church"),(r"coptic|ኮፕት","R","Coptic Orthodox Church"),(r"russian orthodox|serbian","R","Other Eastern Orthodox"),
 (r"catholic|ካቶሊክ|\bcmc\b|capuchin|salesian|comboni|kidane mehret cathedral|holy saviour|nativity cathedral|cathédrale|lazarist|vincentian|jesuit","C","Catholic Church (Archeparchy of Addis Abeba)"),
 (r"international evangelical church|\biec\b","K","International Evangelical Church"),
 (r"evangel|ወንጌላዊ","K","Evangelical (network not identified)"),
 (r"pentecost","T","Pentecostal (network not identified)"),
 (r"orthodox|tewahe?do|ኦርቶዶክስ|ተዋ[ሕህ]ዶ|holy trinity cathedral|selassie cathedral|st\.? george'?s? cathedral|bete ?kristiyan","O","Ethiopian Orthodox Tewahedo Church"),
]
NETC=[(re.compile(a,re.I),b,c) for a,b,c in NET]
DEN={'orthodox':'O','ethiopian_orthodox':'O','orthodox_tewahdo':'O','tewahedo':'O','catholic':'C','roman_catholic':'C','lutheran':'L','ethiopian_evangelical_church_mekane_yesus':'L','pentecostal':'T','assemblies_of_god':'T','baptist':'B','anglican':'E','adventist':'S','seventh_day_adventist':'S','serbian_orthodox':'R','greek_orthodox':'R','coptic_orthodox':'R','armenian_apostolic':'R','evangelical':'K','protestant':'K','mennonite':'M'}
DNET={'O':'Ethiopian Orthodox Tewahedo Church','C':'Catholic Church (Archeparchy of Addis Abeba)','L':'Ethiopian Evangelical Church Mekane Yesus (EECMY)','S':'Seventh-day Adventist Church','R':'Other Eastern Orthodox'}
def classify(n,na,den=''):
    s=n+' '+na
    for rx,f,net in NETC:
        if rx.search(s):
            if f=='O' and den and DEN.get(den) not in (None,'O','R'): break
            return f,net,'name'
    if den in DEN:
        if DEN[den]=='R' and not re.search(r'greek|armenian|coptic|russian|serbian',n,re.I): return 'O',DNET['O'],'osm'
        return DEN[den],DNET.get(DEN[den],''),'osm'
    if re.search(SAINT,s,re.I) and not re.search(r"international|ministr|fellowship|christian cent|worship cent|gospel|evangel|pentecost|bible|jesus|yesus|ኢየሱስ|ወንጌል|ኢንተርናሽናል",s,re.I):
        return 'O','Ethiopian Orthodox Tewahedo Church (judged from its saint dedication)','saint'
    if re.search(r"international|ministr|\bint.?l\b|chapel|tabernacle|sanctuary|revival|deliverance|miracle|power|praise|worship|christian cent|bible church|\bglory\b|\bgrace\b|victory|kingdom|covenant|harvest|restoration|prophetic|apostolic|faith|assembly|gospel|embassy|bible|\bjesus\b|\bchrist\b|life church|family church|city church|house of|holy spirit|anointing|dominion|light house|lighthouse|ኢንተርናሽናል|ኢየሱስ|ክርስቶስ|ቃል|ክብር|ፀጋ|ጸጋ|ቤዛ",s,re.I):
        return 'T','Independent Pentecostal or charismatic church (judged from its name)','name'
    return 'I','',''
def split(nm,en=''):
    nm=re.sub(r'\s+',' ',(nm or '')).strip(' -|/,')
    if not nm: return '',''
    parts=re.split(r'\s*(?:\||–|—| - |/(?=[A-Za-z])|\(|\))\s*',nm)
    lat=' '.join(p for p in parts if p and not eth(p) and re.search('[A-Za-z]{3}',p)).strip()
    am=' '.join(p for p in parts if eth(p)).strip()
    if not lat and eth(nm) and re.search(r'[A-Za-z]{4}',nm):
        lat=' '.join(w for w in nm.split() if not eth(w));am=' '.join(w for w in nm.split() if eth(w))
    if en and not eth(en): lat=en.strip()
    return lat,am
cands=[]
def add(src,i,nm,la,lo,den='',w='',a='',conf=1.0,en=''):
    if not inA(la,lo): return
    if not nm:
        if src!='s': return
        nm={'O':'Unnamed Orthodox church','C':'Unnamed Catholic church'}.get(DEN.get(den,''),'Unnamed church');en=nm
    nm=re.sub(r'\s*(Established|Founded) .*$','',nm or '')
    nm=re.sub(r'በ[፩-፼]+ ?ዓ\.? ?ም\.? ?ተመሠረተ','',nm).replace('ቤተ.ክርስቲያን','ቤተ ክርስቲያን')
    lat,am=split(nm,en)
    full=(lat+' '+am).strip()
    if BAD.search(full) or BAD.search(nm): return
    if not CHR.search(full) and not (src=='s' and den) and not full.startswith('Unnamed'): return
    if re.search(r'[\u0600-\u06ff\u4e00-\u9fff]',lat): lat=re.sub(r'[^\x00-\u024f’‘ ]','',lat).strip()
    tl=0
    if not lat or len(lat)<4:
        if not am: return
        lat=tr(am);tl=1
    lat=re.sub(r'\s+(Ye|_.*)$','',re.sub(r'\s+',' ',lat)).strip(' ,.-_/');lat=lat[:1].upper()+lat[1:]
    if len(lat)>90: lat=lat[:88].rsplit(' ',1)[0]
    cands.append(dict(src=src,id=i,n=lat,na=am,tl=tl,la=la,lo=lo,den=den,w=w,a=a,conf=conf))
for typ,i,la,lo,t in o['pow']+o['bchurch']:
    if la is None: continue
    rel=t.get('religion')
    if rel and rel not in ('christian','orthodox_tewahdo'): continue
    if not (t.get('name') or t.get('name:en')) and rel not in ('christian','orthodox_tewahdo') and not t.get('denomination'): continue
    add('s',typ[0]+str(i),t.get('name') or t.get('name:am') or t.get('name:en'),la,lo,(t.get('denomination') or '').lower().replace(' ','_'),t.get('website') or t.get('contact:website') or '',' '.join(x for x in [t.get('addr:street','')] if x),1.0,t.get('name:en') or '')
ov=duckdb.connect().execute("select id,name,cat,basic_category,confidence,websites,addresses,lat,lon,operating_status from '"+R+"ov_aa.parquet' where basic_category in ('christian_place_of_worship','religious_organization','place_of_worship') or cat ilike '%christian%' or cat ilike '%church%' or cat ilike '%catholic%' or cat ilike '%orthodox%'").fetchall()
for i,n,cat,bc,conf,web,adr,la,lo,st in ov:
    if conf is None or conf<0.45 or (st and st!='open'): continue
    if cat and re.search('muslim|jehovah|mormon|latter|hindu|buddh|sikh|jewish',cat): continue
    if bc=='religious_organization' and conf<0.55: continue
    a=(adr[0]['freeform'] if adr and adr[0] and adr[0].get('freeform') else '') or ''
    den={'roman_catholic_place_of_worship':'catholic','pentecostal_place_of_worship':'pentecostal','anglican_or_episcopal_place_of_worship':'anglican','protestant_place_of_worship':'protestant'}.get(cat,'')
    add('o','ov:'+i,n,la,lo,den,(web[0] if web else ''),a,conf)
print('candidates',collections.Counter(c['src'] for c in cands))
STOP={'church','st','saint','kidus','qidus','of','the','and','bete','kristiyan','cathedral','orthodox','tewahedo','addis','ababa','ethiopia','ethiopian','international','debre','ye','believers','congregation','local'}
def toks(n): return set(w for w in re.findall(r'[a-z]+',(n or '').lower()) if w not in STOP and len(w)>2)
ALIAS=[('michael','mikael'),('mikael','mikael'),('mikiel','mikael'),('gabriel','gebriel'),('gebreal','gebriel'),('gabreal','gebriel'),('medhanealem','medhanealem'),('medhanialem','medhanealem'),('medhane','medhanealem'),('selassie','silasse'),('selase','silasse'),('mariam','mariam'),('maryam','mariam'),('george','giorgis'),('georgis','giorgis'),('kidanemihret','kidane'),('kidanemehret','kidane'),('mehret','kidane'),('mihret','kidane'),('yohanes','yohannes')]
def ntoks(n):
    s=toks(n);out=set()
    for w in s:
        for a,b in ALIAS:
            if w==a: w=b
        if w=='alem': continue
        out.add(w)
    return out
cands.sort(key=lambda c:(0 if c['src']=='s' else 1,-c['conf']))
kept=[]
for c in cands:
    dup=None;tc=ntoks(c['n'])|ntoks(tr(c['na']) if c['na'] else '')
    for d in kept:
        dd=dist(c['la'],c['lo'],d['la'],d['lo'])
        if dd>350: continue
        td=ntoks(d['n'])|ntoks(tr(d['na']) if d['na'] else '')
        if (dd<150 and (tc&td)) or (tc and tc==td and dd<350) or dd<25:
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
