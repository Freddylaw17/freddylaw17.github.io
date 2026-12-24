# Athens (mainland Attica) churches: OpenStreetMap + Overture Maps places + Wikidata; classify; leave out chapels, ruins, non-mainstream
import json,re,math,collections,unicodedata
import geopandas as gpd,pandas as pd,duckdb,numpy as np
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import polygonize,unary_union
from shapely.prepared import prep
from shapely.strtree import STRtree
W='/tmp/at/';R=W+'raw/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326);MO=prep(U.union_all())
def inA(la,lo): return MO.contains(Point(lo,la))
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',(s or '').lower()) if unicodedata.category(c)!='Mn').replace('ς','σ')
KX=math.cos(math.radians(38.0))
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*KX)
# transliteration Latin->Greek-ish fold for matching
LAT=[('agios','αγιοσ'),('agia','αγια'),('agioi','αγιοι'),('panagia','παναγια'),('nikolaos','νικολαοσ'),('georgios','γεωργιοσ'),('dimitrios','δημητριοσ'),('ioannis','ιωαννησ'),('konstantinos','κωνσταντινοσ'),('paraskevi','παρασκευη'),('triada','τριαδα'),('marina','μαρινα'),('eleni','ελενη'),('nektarios','νεκταριοσ'),('spyridon','σπυριδων'),('athanasios','αθανασιοσ'),('panteleimon','παντελεημων'),('irini','ειρηνη'),('ekaterini','αικατερινη'),('fanourios','φανουριοσ'),('charalambos','χαραλαμποσ'),('theodoroi','θεοδωροι'),('taxiarches','ταξιαρχεσ'),('profitis ilias','προφητησ ηλιασ'),('sotira','σωτειρα'),('metamorfosi','μεταμορφωση'),('kimisi','κοιμηση'),('evangelistria','ευαγγελιστρια'),('zoodochos pigi','ζωοδοχοσ πηγη')]
STOP=set('ιεροσ ιερα ιερο ναοσ ναου ναοι ι ν ιν αγιοσ αγια αγιοι αγιου αγιασ αγιων αγ του τησ των και ο η οι εκκλησια εκκλησιασ ενορια ενοριασ μητροπολιτικοσ καθεδρικοσ ενοριακοσ ιερουσ παρεκκλησι παρεκκλησιο church saint st of the holy greek orthodox ορθοδοξοσ ορθοδοξη θεοτοκου παναγια παναγιασ'.split())
def toks(s):
    f=fold(s)
    for a,b in LAT: f=f.replace(a,b)
    return {t[:5] for t in re.sub(r'[^0-9a-zα-ω ]',' ',f).split() if len(t)>2 and t not in STOP}
# ---------- institutions (chapels inside these are left out)
IE=json.load(open(R+'inst.json'))['elements'];IP=[];IK=[]
def poly_of(e):
    if e['type']=='way' and e.get('geometry') and len(e['geometry'])>3:
        c=[(p['lon'],p['lat']) for p in e['geometry']]
        if c[0]==c[-1]: return Polygon(c)
    if e['type']=='relation':
        ls=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in e.get('members',[]) if m.get('geometry') and m.get('role') in ('outer','')]
        try: return unary_union(list(polygonize(unary_union(ls))))
        except Exception: return None
for e in IE:
    g=poly_of(e)
    if g is None or g.is_empty: continue
    t=e.get('tags',{});k=t.get('landuse') or t.get('amenity') or ('airport' if t.get('aeroway') else 'military')
    IP.append(g.buffer(0));IK.append(k)
ITREE=STRtree(IP)
def inst(la,lo):
    p=Point(lo,la)
    for i in ITREE.query(p):
        if IP[i].contains(p): return IK[i]
    return None
EXCL_DEN={'jehovahs_witness','mormon','latter_day_saints','christian_science','unification','unitarian','spiritist','new_apostolic','bible_students','scientology','kimbanguist'}
EXCL=re.compile(r'τελευταιων ημερων|iglesia ni cristo|αθηνασ νικησ|athena nike|ιεχωβ|jehovah|kingdom hall|αιθουσα βασιλειασ|μαρτυρων του ιεχ|latter.day|mormon|scientolog|rosicruc|ροδοσταυρ|bahai|bah[aá].i|μπαχαι|kimbangu|oshun|lectorium|χριστιανικη επιστημη|unification|νεα αποστολικη|new apostolic|θεοσοφ|gurdwara|guru|mosque|τζαμι|τεμενοσ|masjid|azakhana|buddh|sangat|minhaj|quran|temple of m|ζευσ|zeus|олимп|olympieion|apollon|αφροδιτ|aphrodit',re.I)
NONCH=re.compile(r'εκκλησιαστικ[αω] (ειδη|εργοχειρ|ξυλογλυπ)|ειδων|εργαστηρι|ιεροραφει|εκδοσεισ|eshop|shop|κοιμητηρι|νεκροταφει|cemetery|τελετων|teleti|bible society|σφοπ|ινστιτουτ|ιδρυμα νεοτητοσ|θρησκευτικη υπηρεσια|μητροπολη[σ]?$|^ιερα μητροπολ|^ι\.?μ\.? |^μητροπολ[ηισ]+ |αρχιεπισκοπη αθηνων$|ιερα συνοδοσ|ecclesia\.gr|church of greece$|caritas|γραφει|monasteries in greece|mount athos|kentro neotitas|κεντρο νεοτητασ|πνευματικο εργο|σαιτη|συνδεσμοσ|foundation|aeon|κατασκηνωσ|bogue|rock sound|αρχιεπισκοπη|μητροπολισ|archdiocese of|deligios|kismet|scent of|cookware|πατερ ημων|συλλογοσ|τελεται|^pal$|gsideris|αρπαγη|αρωμα τησ|wordofgod|powerofgod|whatsapp|ομαδα αγαπησ|χριστινα|evodia|family unit|win-athens|siaravas|πανταχου|παντου|εικαστικ|προσευχη$|τισ θεοσ|^δραπετσωνα$|^ανακασα$|^καμαριζα$|^ομορφοκλησια$|mitropoleos square|tetraconch|αρχαιο εκκλησακι|ancient chapel',re.I)
CHAPEL=re.compile(r'^ι\.?κ\.? |προσκυνημα|παρεκκλησ|ξωκλησ|ξωκκλησ|εξωκκλησ|εκκλησακι|προσκυνηματ|chapel|καθισμα|ησυχαστηρ',re.I)
def fam(den,name,extra=''):
    d=(den or '').lower();n=fold(name+' '+extra)
    if d=='georgian_orthodox' and not re.search(r'γεωργιαν|georgian|[ა-ჰ]',n): d='greek_orthodox'
    if d in('pentecostal',) and re.search(r'^(agios|agia|αγιοσ|αγια) ',n): d=''
    if 'advent' in d or re.search(r'αντβεντ|advent|adventist',n): return 'D'
    if re.search(r'γ\.?ο\.?χ|γνησιων ορθοδοξ|παλαιοημερολογ|old.calendar|goc\b|iaathgoc|ενιστ|γοχ',n) or d in('greek_old_calendarist','greek_old_calendar_orthodox','γ.ο.χ.'): return 'Q'
    if d in('armenian_apostolic','coptic_orthodox','ethiopian_orthodox','syriac_orthodox') or re.search(r'αρμεν(ικη|ια) ορθοδοξ|αρμενικη εκκλησ|armenian (orthodox|apostolic)|sourp|σουρπ|κοπτ|copt|ethiopi|αιθιοπ|syriac|συριακ|ገ|ቤተ ክርስቲያን',n) and not re.search(r'καθολικ|catholic',n): return 'R'
    if d in('greek_catholic','catholic','roman_catholic','latin','armenian_catholic','maronite','chaldean') or re.search(r'καθολικ|catholic|cattolic|catedral|cathédrale|parrocchia|parafia|katolick|καπουτσιν|capucin|ιησουιτ|jesuit|μανρεσα|manresa|salesian|σαλεσιαν|φραγκισκαν|francisc|sacre|ουρσουλιν|dionysi.* areopag.*(καθεδρ|cathedr)',n): return 'C'
    if d in('russian_orthodox','georgian_orthodox','romanian_orthodox','bulgarian_orthodox','serbian_orthodox','ukrainian_orthodox','antiochian_orthodox') or re.search(r'ρωσικ|russian|русск|рус|ρουμαν|romanian|romana|biserica ortodox|comunitatea ortodox|βουλγαρ|bulgar|българ|храм|γεωργιαν|georgian|ტაძ|σερβικ|serbian|ουκραν|украї|україн|ukrain|πατριαρχειου (αλεξανδρ|ιεροσολυμ|αντιοχ)|μετοχιο πατριαρχ|metochion of the patriarch',n): return 'E'
    if 'anglican' in d or re.search(r'anglican|αγγλικαν|st paul.s athens|church of england|episcopal',n): return 'A'
    if d in('lutheran','reformed','presbyterian') or re.search(r'ελληνικη ευαγγελικη|ευαγγελικη εκκλησια (αθην|πειρ|αμαρ|πευκ|κατερ|ελλαδ)|ε\.?ε\.?ε\.?|eeep|ceeea|greek evangelical|λουθηραν|luther|lutheran|evangelische|ekig|deutsch|svenska|σκανδιναβ|scandinav|norsk|suomen|reformed|πρεσβυτερ|presbyter',n): return 'L'
    if d in('pentecostal','charismatic','neo-pentecostal') or re.search(r'πεντηκοστ|pentecost|penticost|ε\.?α\.?ε\.?π|eaep|ΕΑΕΠ|αποστολικη εκκλησια|apostolic church|assembleia|assembl(y|ies) of god|χαρισματ|charismat|rccg|redeemed christian|christ embassy|rhema|ρημα|church of god|full gospel|lighthouse|jesus is lord|word international|gbi|power of god|cité de consolation|consolation|gloire de dieu|winners|deeper life|pmcc|4th watch|uckg|παγκοσμια εκκλησια|universal church|betel|\bagape\b|hellenic christian church|life church|logos church|kentro pistis|κεντρο πιστησ|christ apostolic|united pentecostal|upcg|ministr|outreach|chapel international|fellowship|glorious',n): return 'T'
    if 'baptist' in d or re.search(r'βαπτιστ|baptist',n): return 'P'
    if d in('evangelical','brethren','free_evangelical','protestant','methodist','christian','church_of_christ','evangelist','nondenominational') or re.search(r'ελευθερ[αη] ευαγγελικ|free evangelical|ευαγγελικ|evangelic|evangelical|ungjillore|χριστιανικη εκκλησια|christian church|international church|bible|βιβλικ|trinity international|korean|한인|华人|中华|chinese|noor|نور|farsi|persian|iranian|immanuel|urban chapel|χριστοσ"?$|αδελφων|brethren|church of christ|εκκλησια του χριστου|κοινωνια ελευθερ|χ\.?α\.?ε\.?ε|filipino|international christian|internationalchurch|great awakening|christian center|christians$|εκκλησια τησ πολησ|εκκλησια "χριστοσ',n): return 'V'
    if d in('greek_orthodox','orthodox','eastern_orthodox') or re.search(r'^(ιεροσ |ι\.? ?ν\.? |ιν |ενορια |καθεδρικοσ |μητροπολιτικοσ |εκκλησια )?(αγ|αι |αη |παναγ|προφητ|μεταμορφ|κοιμησ|ευαγγελ|εισοδ|γεννησ|υψωσ|αναληψ|αναστασ|ζωοδοχ|ταξιαρχ|τιμιου|τιμιοσ|υπαπαντ|τρεισ ιεραρχ|οσι|μεγασ βασιλ|σωτειρ|σωτηρ|παντανασσ|παντοκρατ|χρυσοσπηλ|θεομητορ|εσταυρωμ|καπνικαρ|γοργοεπηκ|ομορφ|φανερωμεν|ιερα μονη|μονη|agios|agia|agioi|ag\.|panagia|profitis|moni|church of (agi|the (holy|metamorph|dormition))|holy (church|metropolitan|apostles)|saint)',n) or re.search(r'ορθοδοξ|orthodox|ενορια|μονη |monastery|μοναστηρ',n): return 'O'
    if re.search(r'(ιερ\w* να\w*|^ι\.? ?ν\.?|^ναοσ |^ναοσ$|εκκλησια|ekklisia|^church of st|\bμετοχι|μοναστηρ|μονη|monastery|manastir|монастыр|βυζαντιν|παλαιοπαναγ|panagitsa|παναγιτσα|καθεδρικ|cathedr|katedraal|ταξιαρχ|αποστολων|ελυθεριοσ|ελευθεριοσ|αγιοσ|αγια|αγιοι|αγιων)',n): return 'O'
    return None
out=[];excl=collections.Counter();chap=[]
# ---------- 1. OpenStreetMap (with footprints)
E=json.load(open(R+'powg.json'))['elements']
for e in E:
    t=e.get('tags',{})
    if t.get('religion') not in ('christian',None): excl['other religion']+=1;continue
    if e['type']=='node': la,lo,ar=e['lat'],e['lon'],None
    elif e['type']=='way' and e.get('geometry'):
        c=[(p['lon'],p['lat']) for p in e['geometry']]
        if len(c)<4: g=Point(c[0])
        else: g=Polygon(c)
        q=g.representative_point();la,lo=q.y,q.x;ar=abs(g.area)*111200*111320*KX if g.geom_type=='Polygon' else None
    elif e['type']=='relation':
        ls=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in e.get('members',[]) if m.get('geometry') and m.get('role') in ('outer','')]
        try: g=unary_union(list(polygonize(unary_union(ls))));q=g.representative_point();la,lo=q.y,q.x;ar=g.area*111200*111320*KX
        except Exception: continue
    else: continue
    if not inA(la,lo): continue
    n=t.get('name') or t.get('name:el') or '';den=t.get('denomination','')
    if den in EXCL_DEN or EXCL.search(fold(n+' '+t.get('operator',''))): excl['non-mainstream or other faith']+=1;continue
    if t.get('historic') in ('ruins','archaeological_site') or t.get('ruins') or t.get('disused') or t.get('abandoned') or 'disused:amenity' in t or t.get('building') in ('ruins','construction') or t.get('construction'): excl['ruin, disused or under construction']+=1;continue
    if t.get('historic')=='wayside_shrine' or t.get('man_made')=='wayside_shrine': excl['wayside shrine']+=1;continue
    if t.get('amenity')=='monastery' and t.get('building') is None and e['type']=='way' and ar and ar>3000: pass
    out.append(dict(src='osm',n=n.strip(),la=la,lo=lo,ar=ar,g=fam(den,n,t.get('operator','')) if (n or den) else ('O' if den=='' else fam(den,'')),den=den,ids=['osm:%s%d'%(e['type'][0],e['id'])],
        a=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),w=t.get('website') or t.get('contact:website') or '',wd=t.get('wikidata',''),bld=t.get('building',''),am=t.get('amenity',''),en=t.get('name:en',''),srcs={'osm'},inst=inst(la,lo)))
def dedupe(L,rad):
    res=[]
    for c in L:
        hit=None
        for m in res[-400:]:
            if dist((c['la'],c['lo']),(m['la'],m['lo']))<=rad and c['n'] and m['n'] and (toks(c['n'])==toks(m['n']) or fold(c['n'])==fold(m['n'])):
                hit=m;break
        if hit:
            hit['ids']+=c['ids'];hit['wd']=hit['wd'] or c['wd'];hit['ar']=max(hit['ar'] or 0,c['ar'] or 0) or None
        else: res.append(c)
    return res
out.sort(key=lambda c:(round(c['la'],2),round(c['lo'],2)));out=dedupe(out,90)
print('osm candidates',len(out),dict(excl))
# ---------- 2. Overture places
OV=duckdb.connect().execute("select id,name,names,cat,confidence,websites,addresses,lo,la,ds from '/tmp/at/raw/ov.parquet'").fetchall()
ovk=[]
for oid,name,names,cat,conf,webs,adr,lo,la,ds in OV:
    if not inA(la,lo): continue
    n=(name or '').strip();f=fold(n)
    if not n or EXCL.search(f) or cat in ('sikh_place_of_worship',): excl['ov non-mainstream or other faith']+=1;continue
    if NONCH.search(f): excl['ov not a church']+=1;continue
    if conf is not None and conf<0.45: excl['ov low confidence']+=1;continue
    w=(webs or [''])[0] or ''
    a=''
    if adr: a=(adr[0].get('freeform') or '') if isinstance(adr[0],dict) else ''
    ovk.append(dict(src='ov',n=n,la=la,lo=lo,ar=None,g=fam('',n,w),den='',ids=['ov:'+oid],a=a,w=w,wd='',bld='',am='',en='',srcs={'ov'},inst=inst(la,lo),conf=conf))
print('overture kept',len(ovk))
# ---------- 3. Wikidata
WD={}
for b in json.load(open(R+'wd.json'))['results']['bindings']:
    q=b['item']['value'].rsplit('/',1)[1];m=re.match(r'Point\(([-\d.]+) ([-\d.]+)\)',b['coord']['value'])
    if not m: continue
    d=WD.setdefault(q,dict(q=q,lo=float(m.group(1)),la=float(m.group(2)),el=b.get('el',{}).get('value',''),en=b.get('en',{}).get('value',''),den=set(),typ=set()))
    if b.get('denLabel'): d['den'].add(b['denLabel']['value'])
    d['typ'].add(b.get('typeLabel',{}).get('value',''))
# ---------- merge Overture into OSM
osm_by_wd={c['wd']:c for c in out if c['wd']}
TREE=None
def near(c,pool,rad):
    best=None;bs=None;tk=toks(c['n'])
    for m in pool:
        d=dist((c['la'],c['lo']),(m['la'],m['lo']))
        if d>rad: continue
        sim=len(tk&toks(m['n']+' '+m.get('en','')))
        fam_ok=(c['g'] is None or m['g'] is None or c['g']==m['g'] or {c['g'],m['g']}<={'O','Q'} and False)
        if not fam_ok: continue
        if d>40 and sim==0 and m['n'] and c['n']: continue
        sc=(sim,-d)
        if bs is None or sc>bs: best,bs=m,sc
    return best
from scipy.spatial import cKDTree
def xy(L): return np.array([[c['la']*111200,c['lo']*111320*KX] for c in L])
KT=cKDTree(xy(out));newov=[]
for c in ovk:
    idx=KT.query_ball_point(xy([c])[0],160)
    m=near(c,[out[i] for i in idx],160)
    if m:
        m['srcs'].add('ov');m['ids'].append(c['ids'][0])
        if not m['n']: m['n']=c['n']
        if m['g'] is None: m['g']=c['g']
        if not m['w'] and c['w']: m['w']=c['w']
        if not m['a'] and c['a']: m['a']=c['a']
    else: newov.append(c)
newov.sort(key=lambda c:(round(c['la'],2),round(c['lo'],2)));n0=len(newov);newov=dedupe(newov,200)
newov=[c for c in newov if (c['conf'] or 0)>=(0.55 if c['g']=='O' else 0.6)]
print('overture matched',len(ovk)-n0,'new',n0,'after dedupe+confidence',len(newov))
ALL=out+newov
KT=cKDTree(xy(ALL));wdn=0
for q,d in WD.items():
    if q in osm_by_wd: osm_by_wd[q]['srcs'].add('wd');osm_by_wd[q]['wdo']=d;wdn+=1;continue
    if not inA(d['la'],d['lo']): continue
    c=dict(n=d['el'] or d['en'],la=d['la'],lo=d['lo'],g=None)
    idx=KT.query_ball_point(xy([c])[0],120);m=near(c,[ALL[i] for i in idx],120)
    if m: m['srcs'].add('wd');m['wd']=m['wd'] or q;m['wdo']=d;wdn+=1
print('wikidata matched',wdn)
for c in ALL:
    d=c.get('wdo')
    if d:
        if not c['en'] and d['en']: c['en']=d['en']
        if not c['n']: c['n']=d['el'] or d['en']
        if c['g'] is None:
            if any('Catholic' in x for x in d['den']): c['g']='C'
            elif 'Armenian Apostolic Church' in d['den']: c['g']='R'
            elif d['den'] & {'Eastern Orthodoxy','Greek Orthodoxy','Church of Greece','Eastern Orthodox Church'}: c['g']='O'
# ---------- church vs chapel rules
keep=[];drop=collections.Counter();UNK=[]
for c in ALL:
    f=fold(c['n'])
    if c['src']=='osm' and c['n'] and NONCH.search(f): drop['not a church (shop, office, cemetery)']+=1;continue
    two=len(c['srcs'])>=2
    if c['inst'] in ('cemetery','grave_yard'): drop['cemetery chapel']+=1;chap.append(c);continue
    if c['inst'] in ('hospital','clinic','nursing_home','military','prison','airport','school','university','college','kindergarten') and c['g'] in ('O',None):
        drop['chapel of a hospital, school, camp or airport']+=1;chap.append(c);continue
    if CHAPEL.search(f) and c['g'] in ('O','Q',None): drop['named as a chapel']+=1;chap.append(c);continue
    if c['src']=='osm' and c['bld']=='chapel' and not two: drop['small chapel building (one source)']+=1;chap.append(c);continue
    if c['src']=='osm' and c['ar'] is not None and c['ar']<70 and not two and c['g'] in ('O',None): drop['small chapel building (one source)']+=1;chap.append(c);continue
    if c['src']=='osm' and not c['n'] and not two and (c['ar'] is None or c['ar']<120): drop['unnamed point or small building (one source)']+=1;continue
    if c['g'] is None:
        if c['src']=='osm' and (c['am']=='place_of_worship' or c['bld'] in ('church','cathedral')): c['g']='O';c['gev']='default (Greek-named church building)'
        else: drop['family unknown (listing only)']+=1;UNK.append(c['n']);continue
    keep.append(c)
print('kept',len(keep),dict(drop))
print(collections.Counter(c['g'] for c in keep))
print('two sources',sum(len(c['srcs'])>=2 for c in keep))
for c in keep: c['srcs']=sorted(c['srcs'])
json.dump(dict(cong=keep,chapels=len(chap),drop=dict(drop),excl=dict(excl)),open(W+'churches0.json','w'),ensure_ascii=False,default=list)
for g in 'ERCALTPVDQ':
    print('==',g,[c['n'] for c in keep if c['g']==g][:60])
print('UNKNOWN',UNK)
# ---------- denomination labels (tradition), in English and Greek, with the evidence used
def den_label(c):
    n=fold(c['n']+' '+c.get('w','')+' '+c.get('en',''));g=c['g']
    R=[(r'ε\.?α\.?ε\.?π|eaep|ελευθερα αποστολικη|free apostolic','Free Apostolic Church of Pentecost','Ελευθέρα Αποστολική Εκκλησία Πεντηκοστής'),
       (r'αποστολικη εκκλησια πεντηκοστ|apostolic church of pentecost','Apostolic Church of Pentecost','Αποστολική Εκκλησία Πεντηκοστής'),
       (r'αποστολικη εκκλησια του χριστου|acocgr','Apostolic Church of Christ','Αποστολική Εκκλησία του Χριστού'),
       (r'rccg|redeemed christian','Redeemed Christian Church of God','Λυτρωμένη Χριστιανική Εκκλησία του Θεού (RCCG)'),
       (r'christ embassy','Christ Embassy','Christ Embassy'),(r'church of god','Church of God','Εκκλησία του Θεού (Church of God)'),
       (r'assembleia de deus|assembl(y|ies) of god','Assemblies of God','Συνελεύσεις του Θεού (Assemblies of God)'),
       (r'jesus is lord','Jesus Is Lord Church','Jesus Is Lord Church'),(r'hellenic christian church|ελληνικη χριστιανικη εκκλσια|hcchurch','Hellenic Christian Church','Ελληνική Χριστιανική Εκκλησία'),
       (r'ελληνικη ευαγγελικη|greek evangelical|ceeea|eeep|ευαγγελικη εκκλησια αμαρ','Greek Evangelical Church (Reformed)','Ελληνική Ευαγγελική Εκκλησία'),
       (r'ελευθερ[αη] ευαγγελικ|κοινωνια ελευθερ|free evangelical','Free Evangelical Churches','Ελεύθερες Ευαγγελικές Εκκλησίες'),
       (r'χ\.?α\.?ε\.?ε','Christian Brethren','Χριστιανικές Αδελφικές Εκκλησίες'),
       (r'svenska|σκανδιναβ','Church of Sweden','Εκκλησία της Σουηδίας'),(r'γερμανικη|ekig|deutsch','Evangelical Church of Germany (German-speaking congregation)','Ευαγγελική Εκκλησία Γερμανίας (γερμανόφωνη)'),
       (r'αρμεν.*καθολικ|armenian catholic','Armenian Catholic Church','Αρμενική Καθολική Εκκλησία'),
       (r'αρμεν|armenian|sourp|garabed|γρηγοριοσ ο φωτιστησ','Armenian Apostolic Church','Αρμενική Αποστολική Εκκλησία'),
       (r'κοπτ|copt','Coptic Orthodox Church','Κοπτική Ορθόδοξη Εκκλησία'),(r'ethiopi|αιθιοπ','Ethiopian Orthodox Tewahedo Church','Αιθιοπική Ορθόδοξη Εκκλησία'),
       (r'ρουμαν|romana|romanian|biserica ortodox','Romanian Orthodox Church','Ρουμανική Ορθόδοξη Εκκλησία'),(r'βουλγαρ|българ|bulgar','Bulgarian Orthodox Church','Βουλγαρική Ορθόδοξη Εκκλησία'),
       (r'γεωργιαν|georgian|[ა-ჰ]','Georgian Orthodox Church','Γεωργιανή Ορθόδοξη Εκκλησία'),(r'πατριαρχειου αλεξανδρ','Patriarchate of Alexandria (metochion)','Πατριαρχείο Αλεξανδρείας (μετόχιο)'),
       (r'ρωσικ|russian|русск|ρωσοσ|ρωσσ','Russian Orthodox Church','Ρωσική Ορθόδοξη Εκκλησία'),(r'αντβεντ|advent','Seventh-day Adventist Church','Εκκλησία Αντβεντιστών της Εβδόμης Ημέρας'),
       (r'anglican|αγγλικαν|παυλοσ|paul','Church of England (Diocese in Europe)','Αγγλικανική Εκκλησία (Επισκοπή Ευρώπης)'),
       (r'korean|한인','Korean Protestant church','Κορεατική προτεσταντική εκκλησία'),(r'华人|chinese','Chinese Christian church','Κινεζική χριστιανική εκκλησία'),
       (r'نور|noor','Persian-speaking evangelical church','Περσόφωνη ευαγγελική εκκλησία'),(r'ungjillore|shqip','Albanian evangelical church','Αλβανική ευαγγελική εκκλησία'),
       (r'betel|agape|penticost','Romanian Pentecostal church','Ρουμανική πεντηκοστιανή εκκλησία')]
    DT={'russian_orthodox':('Russian Orthodox Church','Ρωσική Ορθόδοξη Εκκλησία'),'romanian_orthodox':('Romanian Orthodox Church','Ρουμανική Ορθόδοξη Εκκλησία'),'bulgarian_orthodox':('Bulgarian Orthodox Church','Βουλγαρική Ορθόδοξη Εκκλησία'),'ukrainian_orthodox':('Orthodox Church of Ukraine','Ορθόδοξη Εκκλησία της Ουκρανίας')}
    if g=='E' and c['den'] in DT: return DT[c['den']]+('OpenStreetMap denomination tag',)
    for rx,en,el in (R if g not in ('O','Q') else []):
        if re.search(rx,n): return en,el,'name'
    if g=='O': return 'Church of Greece','Εκκλησία της Ελλάδος',('OpenStreetMap denomination tag' if c['den'] in ('greek_orthodox','orthodox') else 'name or dedication')
    if g=='Q': return 'Genuine Orthodox Christians (Old Calendarist, not in communion with the Church of Greece)','Γνήσιοι Ορθόδοξοι Χριστιανοί (παλαιοημερολογίτες, εκτός κοινωνίας με την Εκκλησία της Ελλάδος)','name or OpenStreetMap tag'
    if g=='C': return 'Catholic Church (Archdiocese of Athens)','Καθολική Εκκλησία (Αρχιεπισκοπή Αθηνών)','name or tag'
    if g=='E': return 'Other Orthodox church','Άλλη ορθόδοξη εκκλησία','OpenStreetMap denomination tag'
    if g=='T': return 'Independent Pentecostal or charismatic church','Ανεξάρτητη πεντηκοστιανή ή χαρισματική εκκλησία','name or listing'
    if g=='V': return 'Independent evangelical church','Ανεξάρτητη ευαγγελική εκκλησία','name or listing'
    return '','',''
for c in keep:
    c['den_en'],c['den_el'],c['ev']=den_label(c)
k2=[]
for c in keep:
    if c['g'] not in ('O','Q','C') and not c['den_en'].startswith('Independent'):
        m=[x for x in k2 if x['den_en']==c['den_en'] and dist((x['la'],x['lo']),(c['la'],c['lo']))<400]
        if m:
            m=m[0];m['ids']+=c['ids'];m['srcs']=sorted(set(m['srcs'])|set(c['srcs']))
            if m['src']!='osm' and c['src']=='osm': m['la'],m['lo'],m['src'],m['n']=c['la'],c['lo'],'osm',c['n'] or m['n']
            continue
    k2.append(c)
print('non-Orthodox duplicates merged',len(keep)-len(k2));keep=k2
import collections as _c
print(_c.Counter(c['den_en'] for c in keep).most_common(40))
json.dump(dict(cong=keep,chapels=len(chap),drop=dict(drop),excl=dict(excl)),open(W+'churches0.json','w'),ensure_ascii=False,default=list)
