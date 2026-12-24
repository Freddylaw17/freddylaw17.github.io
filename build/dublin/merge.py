import os
# Merge denomination directories (Archdiocese of Dublin, Church of Ireland Dublin & Glendalough, Methodist Church in Ireland,
# RCCG Ireland, Presbyterian Dublin and Munster Presbytery) with OpenStreetMap churches in County Dublin; family; placement; privacy.
import json,re,math,collections,importlib.util
from shapely.geometry import Point,shape
from shapely.ops import unary_union
from shapely.strtree import STRtree
from rapidfuzz import fuzz
W='/tmp/dub/work/';O='/tmp/dub/'
spec=importlib.util.spec_from_file_location('gc','/mnt/project-files/dublin-church-map/build/geocode.py');gc=importlib.util.module_from_spec(spec);spec.loader.exec_module(gc)
A=json.load(open(W+'areas.json'))['features'];AP=[shape(f['geometry']) for f in A];AT=STRtree(AP);CO=unary_union(AP)
def area(la,lo):
    p=Point(lo,la)
    for i in AT.query(p):
        if AP[i].contains(p): return A[i]['properties']
def inco(la,lo): return la is not None and CO.contains(Point(lo,la))
FAM=[('C','Catholic','#b23a3a'),('E','Church of Ireland (Anglican)','#7d3c98'),('P','Presbyterian','#0f7c86'),('G','Methodist','#2e8b57'),('B','Baptist','#d2691e'),('T','Pentecostal and Charismatic','#c2185b'),('O','Orthodox and Eastern','#8a6d1f'),('L','Lutheran','#4a6fa5'),('M','Brethren','#6b8e23'),('S','Salvation Army','#e53935'),('A','Seventh-day Adventist','#5d7a1f'),('V','Other Protestant and evangelical','#2f6fb0'),('I','Independent and other','#455a64')]
FN={k:n for k,n,_ in FAM}
BAD=re.compile(r"jehovah|kingdom hall|latter[- ]day|mormon|christadelphian|christian science|church of christ,? scientist|unitarian|quaker|friends meeting|religious society of friends|universal church|\buckg\b|new apostolic|spiritualis|unification|iglesia ni cristo|luz del mundo|shincheonji|world mission society|church of god world mission|living stream|local church|oneness|united pentecostal|jesus name|swedenborg|theosoph|bah[aá]'?i|mosque|masjid|islam|hindu|sikh|buddh|synagogue|jewish|scientolog|krishna",re.I)
DEN={'roman_catholic':'C','catholic':'C','greek_catholic':'C','syro-malabar':'C','anglican':'E','church_of_ireland':'E','presbyterian':'P','methodist':'G','baptist':'B','pentecostal':'T','elim_pentecostal':'T','apostolic':'T','apostolic_pentecostal':'T','assemblies_of_god':'T','romanian_orthodox':'O','russian_orthodox':'O','greek_orthodox':'O','coptic_orthodox':'O','indian_orthodox':'O','orthodox':'O','serbian_orthodox':'O','antiochian_orthodox':'O','ethiopian_orthodox':'O','eritrean_orthodox':'O','lutheran':'L','brethren':'M','salvation_army':'S','seventh_day_adventist':'A','moravian':'V','evangelical':'V','protestant':'V','multi-denominational_protestant':'V','methodist;presbyterian':'G','gospel':'T','nondenominational':'I'}
DENN={'roman_catholic':'Catholic','anglican':'Church of Ireland','presbyterian':'Presbyterian Church in Ireland','methodist':'Methodist Church in Ireland','baptist':'Baptist','pentecostal':'Pentecostal','elim_pentecostal':'Elim Pentecostal Church','apostolic':'Apostolic Church','apostolic_pentecostal':'Apostolic Church','romanian_orthodox':'Romanian Orthodox Church','russian_orthodox':'Russian Orthodox Church','greek_orthodox':'Greek Orthodox (Ecumenical Patriarchate)','coptic_orthodox':'Coptic Orthodox Church','indian_orthodox':'Malankara Orthodox Syrian Church','lutheran':'Lutheran Church in Ireland','brethren':'Brethren (assembly)','salvation_army':'Salvation Army','seventh_day_adventist':'Seventh-day Adventist Church','moravian':'Moravian Church','methodist;presbyterian':'Methodist and Presbyterian (joint)'}
NET=[(r'redeemed christian church of god|\brccg\b','T','Redeemed Christian Church of God'),(r'\belim\b','T','Elim Pentecostal Church'),(r'assembl(y|ies) of god','T','Assemblies of God Ireland'),(r'vineyard','T','Vineyard Churches'),(r'deeper (christian )?life','T','Deeper Christian Life Ministry'),(r'winners|living faith','T','Living Faith Church (Winners Chapel)'),(r'christ apostolic','T','Christ Apostolic Church'),(r'church of pentecost','T','Church of Pentecost'),(r'mountain of fire','T','Mountain of Fire and Miracles Ministries'),(r'apostolic church','T','Apostolic Church'),(r'hillsong','T','Hillsong'),(r'c3 ','T','C3 Church Global'),(r'presbyterian','P','Presbyterian Church in Ireland'),(r'methodist','G','Methodist Church in Ireland'),(r'baptist','B','Baptist'),(r'lutheran','L','Lutheran Church in Ireland'),(r'salvation army','S','Salvation Army'),(r'adventist','A','Seventh-day Adventist Church'),(r'romanian orthodox','O','Romanian Orthodox Church'),(r'russian orthodox','O','Russian Orthodox Church'),(r'coptic','O','Coptic Orthodox Church'),(r'antiochian','O','Antiochian Orthodox Church'),(r'greek orthodox','O','Greek Orthodox (Ecumenical Patriarchate)'),(r'syro[- ]malabar','C','Syro-Malabar Catholic Church'),(r'mar thoma','O','Mar Thoma Syrian Church'),(r'church of ireland','E','Church of Ireland'),(r'brethren|gospel hall','M','Brethren (assembly)'),(r'moravian','V','Moravian Church'),(r'calvary chapel','V','Calvary Chapel'),(r'evangelical','V','Evangelical')]
FIX={'rathmines gospel hall':'M','fairview hall':'M','knocklyon church of christ':'V','mageough chapel':'E',"st patrick's garrison church":'C'}
def family(n,den=''):
    s=n.lower()
    if s in FIX: return FIX[s]
    if 'gospel hall' in s: return 'M'
    if den in DEN and den!='nondenominational': return DEN[den]
    for rx,f,_ in NET:
        if re.search(rx,s): return f
    if re.search(r'orthodox',s): return 'O'
    if re.search(r'catholic|our lady|\bst\.? |saint |holy|immaculate|sacred heart|blessed|assumption|annunciation|nativity|visitation|transfiguration|corpus christi|christ the king',s) and not den: return 'C' if not re.search(r'church of ireland',s) else 'E'
    if re.search(r'pentecost|charismatic|full gospel|revival|deliverance|miracle|holy ghost|anointed|tabernacle|kingdom|glory|praise|victory|overcomers',s): return 'T'
    return 'I'
def network(n,den,g):
    s=n.lower()
    for rx,f,nm in NET:
        if re.search(rx,s) and f==g: return nm,'name'
    if den in DENN: return DENN[den],'osm'
    return '',''
LANGS=[('Polish',r'polish|polska|polskie'),('Romanian',r'romanian|român'),('Lithuanian or Latvian',r'lithuan|latvian'),('Russian',r'russian'),('Ukrainian',r'ukrain'),('Brazilian or Portuguese',r'brazil|portugu|igreja'),('Spanish',r'spanish|hispan|latino|iglesia'),('French',r'french|francophone|église|eglise'),('Italian',r'italian'),('German',r'german|deutsch'),('Chinese',r'chinese|mandarin|cantonese'),('Korean',r'korean'),('Filipino',r'filipino|philippine'),('Indian',r'indian|malayalam|syro[- ]malabar|mar thoma|tamil|kerala'),('Arabic or Coptic',r'arabic|coptic|egyptian|antiochian'),('Eritrean or Ethiopian',r'eritrean|ethiopian'),('African',r'african|nigerian|ghana|congo|redeemed christian church of god|\brccg\b|deeper life|winners|christ apostolic|mountain of fire|church of pentecost|celestial'),('Irish language',r'gaeilge|\bséipéal\b')]
def langs(n): return [l for l,rx in LANGS if re.search(rx,n,re.I)]
GEN=re.compile(r"\b(the|church|of|and|in|parish|st|saint|saints|catholic|roman|chapel|dublin|co|county|presbyterian|methodist|ireland|community|centre)\b",re.I)
def core(n): return re.sub(r'\s+',' ',GEN.sub(' ',re.sub(r"[^\w ]",' ',n.lower().replace('’',"'").replace("'s",'')))).strip()
def km(a,b,c,d): return math.hypot((a-c)*111.2,(b-d)*66.4)
EIR=re.compile(r'\b([AC-FHKNPRTV-Y]\d{2}|D6W)\s?([0-9AC-FHKNPRTV-Y]{4})\b')
drop=collections.Counter()
# ---------- OSM
osm=[]
for typ,i,la,lo,t in json.load(open(O+'osm_pow.json')):
    nm=(t.get('name') or t.get('name:en') or '').strip();den=t.get('denomination','')
    if not inco(la,lo): continue
    if den in('jehovahs_witness','mormon','christ_scientist','unitarian','quaker','spiritualist','new_apostolic') or BAD.search(nm): drop['OSM: non-mainstream group']+=1;continue
    if t.get('historic') in ('ruins','church','monastery') and t.get('ruins')!='no' and (t.get('ruins') or 'ruin' in nm.lower() or t.get('disused') or t.get('abandoned')): drop['OSM: ruin']+=1;continue
    if not nm or nm.lower() in('chapel','church'): drop['OSM: no name']+=1;continue
    if re.search(r'^former |mortuary|chapel of repose|holy well|\bwell of\b|toberbunny|omni centre',nm,re.I): drop['OSM: former church, holy well or mortuary chapel']+=1;continue
    if re.search(r'hospital|hospice|school|college|universit|convent|nursing|chapel of rest|funeral|cemetery|crematorium|airport|prison|barracks|oratory of|retreat|monastery|abbey ruin|ruins?\b',nm,re.I) and not re.search(r'\bparish\b',nm,re.I): drop['OSM: institutional chapel or ruin']+=1;continue
    g=family(nm,den);nw,nws=network(nm,den,g)
    osm.append(dict(n=nm,g=g,la=la,lo=lo,den=den,w=t.get('website') or t.get('contact:website') or '',a=' '.join(x for x in [t.get('addr:housenumber',''),t.get('addr:street','')] if x),z=t.get('addr:postcode',''),src='%s/%d'%({'n':'node','w':'way','r':'relation'}[typ],i),nw=nw,nws=nws,used=False))
print('osm kept',len(osm),drop)
def match(la,lo,g,nm,R):
    best=None
    for o in osm:
        if o['used'] and False: pass
        d=km(la,lo,o['la'],o['lo'])
        if d>R: continue
        ok=g==o['g'] or o['g']=='I' or (g in 'EG' and o['g'] in 'EGPV')
        if not ok: continue
        s=fuzz.token_set_ratio(core(nm),core(o['n'])) if core(nm) and core(o['n']) else 0
        sc=s-40*d
        if (s>=70 or d<0.08) and (best is None or sc>best[0]): best=(sc,o,d)
    return best
cong=[]
FB=json.load(open(W+'fallback.json')) if os.path.exists(W+'fallback.json') else {}
def add(n,g,la,lo,p,ti,dn,nw,nws,a='',z='',w='',src=''):
    m=match(la,lo,g,n,{'building':0.25,'address':0.6,'loc':2.0}[p]) if la is not None and p!='area' else None
    ev=''
    if m:
        o=m[1];o['used']=True;la,lo=o['la'],o['lo'];p='building';ev=o['src']
        w=w or o['w'];a=a or o['a']
    cong.append(dict(n=n,g=g,la=la,lo=lo,p=p,ti=ti,dn=dn,nw=nw,nws=nws,a=a,z=z,w=w,ev=ev))
def placeq(q1,q2):
    r1=gc.cache.get(q1) or [];r2=gc.cache.get(q2) or []
    for r in r1:
        if r['key']=='amenity' and r['val']=='place_of_worship': return r['la'],r['lo'],'building',r['disp'],30
    for r in r1+r2:
        if (r.get('rank') or 0)>=26: return r['la'],r['lo'],'address',r['disp'],r['rank']
    for r in r1+r2: return r['la'],r['lo'],'loc',r['disp'],r.get('rank') or 0
    return None,None,'none','',0
def nrm(s): return re.sub(r'[^a-z]','',s.lower().replace('saint','st'))
def placecheck(n,a,disp,rank,p=''):
    # the place in the church's name (after the last comma) must appear in the address or in the geocoder's answer
    if rank and rank<16: return False
    if re.search(r'(Co\.?|County)\s*(Kildare|Wicklow|Meath|Wexford|Louth)',a): return False
    street=re.search(r'road|street|avenue|drive|park|lane|walk|vale|grove|crescent|way|place|square|terrace|hill|green',a,re.I)
    if p=='building': return True
    if ',' in n and not street:
        pl=nrm(n.rsplit(',',1)[1].split('/')[0])
        if pl and pl not in nrm(a) and pl not in nrm(disp): return False
    return True
# ---------- Catholic
for P_ in json.load(open(W+'dd_parishes.json')):
    for c in P_['churches']:
        if not c['n'] or c['n']=='Map': continue
        la,lo,p,disp,rk=placeq(c['n']+', '+c['a'],c['a'])
        if la is None and FB.get(c['n']+', '+c['a']): la,lo,p,disp,rk=FB[c['n']+', '+c['a']]
        if la is not None and not placecheck(c['n'],c['a'],disp,rk,p):
            drop['Catholic: listed address too vague or names another place']+=1;continue
        if la is None or not inco(la,lo):
            if la is None: drop['Catholic: not placed']+=1
            else: drop['Catholic: outside County Dublin']+=1
            continue
        if re.search(r'hospital|hospice|nursing|prison|airport|college|universit|school',c['n'],re.I) and not re.search('parish',c['n'],re.I): drop['Catholic: chaplaincy in an institution']+=1;continue
        z=' '.join(EIR.search(c['a']).groups()) if EIR.search(c['a']) else ''
        add(c['n'],'C',la,lo,p,'d','Parish of '+P_['parish']+', Archdiocese of Dublin (dublindiocese.ie parish directory)','Catholic Archdiocese of Dublin','directory',a=c['a'],z=z,w=P_['web'])
# ---------- Church of Ireland
for c in json.load(open(W+'coi_churches.json')):
    if re.search(r'hospital|college|theological|church of ireland house|outreach|institute|school',c['n']+' '+c['parish'],re.I): drop['Church of Ireland: not a parish church']+=1;continue
    if not inco(c['la'],c['lo']): drop['Church of Ireland: outside County Dublin']+=1;continue
    add(c['n'],'E',c['la'],c['lo'],'address','d','Parish of '+c['parish'].strip()+', Church of Ireland Diocese of Dublin and Glendalough (dublin.anglican.org parish map)','Church of Ireland, Diocese of Dublin and Glendalough','directory')
# ---------- Methodist
for c in json.load(open(W+'methodist.json')):
    if not inco(c['la'],c['lo']): drop['Methodist: outside County Dublin']+=1;continue
    n=c['n'] if re.search('church|community|junction|korean',c['n'],re.I) else c['n'].replace(', Co. Dublin','')+' Methodist Church'
    w=re.sub(r'[^\x21-\x7e]+$','',c['w'])
    z=' '.join(EIR.search(c['a']).groups()) if EIR.search(c['a']) else ''
    add(n,'G',c['la'],c['lo'],'address','d','Methodist Church in Ireland, '+c['circ']+' (irishmethodist.org church finder)','Methodist Church in Ireland','directory',a=re.sub(r'^\(Temporary location change\)\s*,\s*','',c['a']),z=z,w=w)
# ---------- RCCG
PUBLIC=re.compile(r'unit|centre|center|school|club|hall|park|industrial|business|estate|office|scout|church|hotel|community|main street|dublin street|enterprise',re.I)
for c in json.load(open(W+'rccg.json')):
    q=c['a'];r=gc.cache.get(q) or []
    if not r:
        q2=re.sub(r'^(Unit|Office)\s*\w+,?\s*','',q);r=gc.cache.get(q2) or []
    if not r and FB.get(c['a']): f=FB[c['a']];r=[{'la':f[0],'lo':f[1],'rank':26 if f[2]=='address' else 16}]
    if not r: drop['RCCG: not placed']+=1;continue
    la,lo=r[0]['la'],r[0]['lo']
    if not inco(la,lo): drop['RCCG: outside County Dublin']+=1;continue
    pub=bool(PUBLIC.search(c['a']))
    z=' '.join(EIR.search(c['a']).groups()) if EIR.search(c['a']) else ''
    n='RCCG '+c['n'] if 'rccg' not in c['n'].lower() else c['n']
    if pub: add(n,'T',la,lo,'address' if (r[0].get('rank') or 0)>=26 else 'loc','d','Redeemed Christian Church of God, Ireland (rccgireland.org Dublin parish list)','Redeemed Christian Church of God','directory',a=re.sub(r'\s+',' ',c['a']).strip(' .'),z=z)
    else: add(n,'T',la,lo,'area','d','Redeemed Christian Church of God, Ireland (rccgireland.org Dublin parish list)','Redeemed Christian Church of God','directory')
# ---------- Presbyterian
for c in json.load(open(W+'seeds.json')):
    r=gc.cache.get(c['q']) or []
    if not r: drop['Presbyterian: not placed']+=1;continue
    la,lo=r[0]['la'],r[0]['lo'];p='building' if r[0]['key']=='amenity' else ('address' if (r[0].get('rank') or 0)>=26 else 'loc')
    add(c['n'],'P',la,lo,p,'d',c['src']+' (congregation list)','Presbyterian Church in Ireland','directory')
nd=len(cong)
# ---------- OSM only
for o in osm:
    if o['used']: continue
    # second chance: same-family directory church within 60 m (twin listing)
    if any(km(o['la'],o['lo'],c['la'],c['lo'])<0.06 and (c['g']==o['g'] or o['g']=='I') for c in cong[:nd] if c['la'] is not None): drop['OSM: next to a directory church']+=1;continue
    cong.append(dict(n=o['n'],g=o['g'],la=o['la'],lo=o['lo'],p='building',ti='s',dn='',nw=o['nw'],nws=o['nws'],a=o['a'],z=o['z'],w=o['w'],ev=o['src']))
# ---------- dedupe: same name within 300 m
out=[]
for c in cong:
    if any(core(c['n'])==core(o['n']) and km(c['la'],c['lo'],o['la'],o['lo'])<0.3 for o in out): drop['duplicate listing']+=1;continue
    out.append(c)
cong=out
for c in cong:
    a=area(c['la'],c['lo']);c['ed']=a['id'] if a else '';c['b']=a['b'] if a else '';c['nt']=a['n'] if a else ''
    c['fm']=FN[c['g']];c['L']=langs(c['n'])
    if c['p']=='area' and a:
        pt=shape([f for f in A if f['properties']['id']==a['id']][0]['geometry']).representative_point();c['la'],c['lo']=round(pt.y,5),round(pt.x,5)
    c['t']={'C':'Catholic','O':'Orthodox and Eastern'}.get(c['g'],'Protestant and other')
print('churches',len(cong),'directory',sum(1 for c in cong if c['ti']=='d'),'osm only',sum(1 for c in cong if c['ti']=='s'),'both',sum(1 for c in cong if c['ti']=='d' and c['ev']))
print(collections.Counter(c['fm'] for c in cong).most_common())
print(collections.Counter(c['p'] for c in cong),collections.Counter(c['b'] for c in cong))
print(drop)
json.dump(dict(fam=FAM,cong=cong,drop=dict(drop)),open(W+'churches.json','w'),ensure_ascii=False)
