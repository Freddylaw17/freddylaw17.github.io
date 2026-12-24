# Bucharest + Ilfov churches: merge OpenStreetMap, the Archdiocese of Bucharest parish list (Orthodox), the national
# register of places of worship (CIMEC), the Roman Catholic Archdiocese of Bucharest parish list, Overture Maps
# listings and Wikidata (confirmation only); classify family; leave out non-mainstream groups and non-church points.
import json,re,math,collections,unicodedata
import geopandas as gpd,pandas as pd,duckdb
from shapely.geometry import Point
from shapely.prepared import prep
W='/tmp/bu/';R=W+'raw/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326);MO=prep(U.union_all())
def inA(la,lo): return MO.contains(Point(lo,la))
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',(s or '').lower()) if unicodedata.category(c)!='Mn')
def norm(s): return re.sub(r'[^0-9a-z ]',' ',fold(s).replace('ş','s').replace('ţ','t'))
STOP=set('biserica bisericii parohia parohiei sf sfantul sfanta sfintii sfintilor sfintului ierarh ierarhul mucenic mucenita mare marele mc cuv cuvioasa cuvioasei cuviosul prooroc proorocul apostol apostolul ap arh arhanghel arhanghelii arhangheli si de din la cu pe a al ale lui bucuresti ilfov capela schitul schit manastirea ortodoxa ortodox romana crestina crestin noua nou vechi veche ii iii iv prima doua church saint st of the parish domnului maicii nasterea adormirea intrarea ingeri inaltarea schimbarea botezatorul imparati'.split())
def toks(s): return {t[:6] for t in norm(s).split() if len(t)>2 and t not in STOP}
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*math.cos(math.radians(44.43)))
EXCL_DEN={'jehovahs_witness','mormon','latter_day_saints','christian_science','unification','unitarian','spiritist','new_apostolic','bible_students'}
EXCL_NAME=re.compile(r'martorii lui iehova|martorilor lui iehova|sala regatului|jw\.org|sfin[țt]ilor din zilele din urm|latter-day|mormon|unitolog|urantia|cthulhu|scientolog|biserica unificarii|new apostolic|noua apostolic|studen[țt]ii in biblie|adunarea studen',re.I)
def fam(den,name,extra=''):
    d=(den or '').lower();n=norm(name)+' '+norm(extra)
    if 'advent' in d or 'advent' in n: return 'D'
    if d=='greek_catholic' or re.search(r'greco catol|greco catolic|unita cu roma',n): return 'G'
    if d in('roman_catholic','catholic','latin') or re.search(r'romano catol|catolic|catholic|sacre coeur|barati|baratia',n): return 'C'
    if d in('armenian_apostolic','coptic_orthodox','old_believers','russian_orthodox','greek_orthodox','bulgarian_orthodox','serbian_orthodox','old_rite') or re.search(r'armean|armenian|copt|lipovene|staroveri|rit vechi|stil vechi|ortodoxa greaca|biserica rusa|bulgar',n): return 'E'
    if d in('romanian_orthodox','orthodox') or re.search(r'ortodox|parohia|oastea domnului',n): return 'O'
    if re.search(r'luteran|lutheran|reformat|reformed|evanghelica c a|evangelica|augustan|calvin',n) or d in('lutheran','reformed'): return 'L'
    if 'baptist' in d or 'baptist' in n: return 'P'
    if d in('pentecostal','neo-pentecostal','charismatic') or re.search(r'penticost|pentecost|harismat|charismat|rccg|redeemed christian|citam|vestea buna',n): return 'T'
    if 'anglican' in d or 'anglican' in n: return 'A'
    if d in('evangelical','brethren','free_evangelical','protestant','methodist','presbyterian','christian') or re.search(r'dupa evanghelie|evanghelic|crestina|international church|nepali church',n): return 'V'
    if re.search(r'^biserica (sf|sfant|sfint|cuv|adormirea|nasterea|buna vestire|inaltarea|intrarea|schimbarea|izvorul|acoperamantul|invierea|pogorarea|duminica|tuturor|bunavestire|sfintii|sfanta|sfantul|sf\b)',norm(name)): return 'O'
    return None
out=[]
# ---------- 1. OpenStreetMap
excl=[]
for k,i,la,lo,t in json.load(open(W+'osm_pow.json')):
    if not inA(la,lo): continue
    n=t.get('name') or t.get('name:ro') or '';den=t.get('denomination','')
    if den in EXCL_DEN or EXCL_NAME.search(n+' '+t.get('operator','')): excl.append((n,den or 'name','osm'));continue
    if t.get('disused') or t.get('abandoned') or 'disused:amenity' in t or t.get('construction') or t.get('building')=='construction': excl.append((n,'disused or under construction','osm-skip'));continue
    out.append(dict(src='osm',n=n,la=la,lo=lo,g=fam(den,n,t.get('operator','')),w=t.get('website') or t.get('contact:website') or '',den=den,ids=['osm:%s%s'%(k,i)],
        a=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),wd=t.get('wikidata',''),bld=t.get('building',''),en=t.get('name:en',''),srcs={'osm'}))
print('osm kept',len(out),'excluded',len(excl))
merged=out
def best_match(la,lo,rad,name,fams,need_sim_beyond=120,used=None):
    tk=toks(name);best=None;bs=None
    for m in merged:
        if fams and m['g'] not in fams and m['g'] is not None: continue
        d=dist((la,lo),(m['la'],m['lo']))
        if d>rad: continue
        sim=len(tk&toks((m['n'] or '')+' '+(m.get('hram') or '')))
        if d>need_sim_beyond and sim==0: continue
        if used is not None and id(m) in used: continue
        sc=(sim>0,-d)
        if bs is None or sc>bs: best,bs=m,sc
    return best

def dzof(la,lo):
    h=U[U.contains(Point(lo,la))];return h.dz.iloc[0] if len(h) else None
def addr_dz(a):
    m=re.search(r'sector(?:ul)?\s*(\d)',a,re.I)
    if m: return 'Sector '+m.group(1)
    for d in set(U.dz):
        if d.startswith('Sector'): continue
        if norm(d) and re.search(r'\b'+re.escape(norm(d))+r'\b',norm(a)): return d
    return None
def name_pass(nm,hram,a,used):
    dt=toks(re.sub(r'^Parohia\s+','',nm))-toks(hram)
    if not dt: return None
    z=addr_dz(a);c=[]
    for m in merged:
        if id(m) in used or m['g'] not in ('O',None) or 'osm' not in m['srcs']: continue
        if '_dz' not in m: m['_dz']=dzof(m['la'],m['lo'])
        if z and m['_dz']!=z: continue
        if dt & toks(m['n'] or ''): c.append(m)
    return c[0] if len(c)==1 else None
# ---------- 2. Archdiocese of Bucharest parish list (Orthodox)
nog=[];used=set();arb_new=0
RAD={'address':250,'street':600,'locality':3000}
for p in json.load(open(R+'arb_geo.json')):
    nm=re.sub(r'\s+',' ',p['n']).strip();hram=p['hram'].strip()
    site=next((l for l in p['links'] if not re.search(r'gmail|yahoo|facebook',l)),'')
    a=re.sub(r',?\s*jud\.\s*Ilfov.*$','',re.split(r',?\s*(?:tel|telefon|e-?mail|site)\b',p['a'],flags=re.I)[0]).strip(' ,;')
    m=None
    if p['ll'] and inA(*p['ll']):
        la,lo=p['ll'];m=best_match(la,lo,RAD[p['prec']],nm+' '+hram,{'O'},need_sim_beyond=(120 if p['prec']=='address' else 0),used=used)
    if not m: m=name_pass(nm,hram,p['a'],used)
    if not m and not (p['ll'] and inA(*p['ll'])): nog.append((nm,'address not found: '+a));continue
    if m: la,lo=m['la'],m['lo']
    rec=dict(n_dir=nm,hram=hram,den='Romanian Orthodox Church – Archdiocese of Bucharest',den_ro='Biserica Ortodoxă Română – Arhiepiscopia Bucureștilor',dirn='Archdiocese',adr=a,site=site)
    if m:
        used.add(id(m));m['srcs'].add('arb');m['ids'].append('arb:'+nm);m.update({k:v for k,v in rec.items() if k!='site'});m['g']='O'
        if site and not m.get('w'): m['w']=site
        if not m.get('a'): m['a']=a
    else:
        merged.append(dict(src='arb',n='',la=la,lo=lo,g='O',w=site,ids=['arb:'+nm],a=a,srcs={'arb'},prec=p['prec'],**{k:v for k,v in rec.items() if k!='site'}));arb_new+=1
print('arb matched',len(used),'added',arb_new,'not placed',len(nog))
import sys;sys.path.insert(0,'/tmp/bu/build');from geo import street_geocode,skey,parse_ro,full_street
def addr_key(a):
    st,num,sec,loc=parse_ro(a or '')
    if not st:
        m=re.match(r'\s*(?:str\.|strada|calea|bd\.|șos\.|sos\.|aleea|intr\.|piața)?\s*([^,0-9]+?)\s*(\d+[A-Za-z]?)?\s*$',a or '',re.I)
        if not m: return ('','')
        st,num=m.group(1),m.group(2) or ''
    return skey(st),(num or '').lower()
def sk_full(a):
    st,num,_,_=parse_ro(a)
    if st: return full_street(st)
    return re.sub(r'\s*\d+[A-Za-z]?\s*$','',a or '')
TOWNPT={}
for _,u in U.iterrows():
    if u.kind=='i': p=u.geometry.representative_point();TOWNPT[fold(u.n)]=(p.y,p.x)
# ---------- 3. national register of places of worship (CIMEC)
CF={'Orthodox':'O','Baptist':'P','Roman-Catholic':'C','Seventh Day-Adventist':'D','Evangelic':'V','Greek-Catholic':'G','Old-Rite Russian Orthodox':'E','Reformed':'L','Anglican':'A'}
CDEN={'Orthodox':('Romanian Orthodox Church','Biserica Ortodoxă Română'),'Baptist':('Baptist Union of Romania','Uniunea Bisericilor Creștine Baptiste din România'),'Roman-Catholic':('Roman Catholic Archdiocese of Bucharest','Arhiepiscopia Romano-Catolică de București'),
 'Seventh Day-Adventist':('Seventh-day Adventist Church in Romania','Biserica Creștină Adventistă de Ziua a Șaptea din România'),'Evangelic':('Romanian Evangelical Church (Biserica Evanghelică Română)','Biserica Evanghelică Română'),
 'Greek-Catholic':('Romanian Church United with Rome, Greek-Catholic','Biserica Română Unită cu Roma, Greco-Catolică'),'Old-Rite Russian Orthodox':('Russian Orthodox Old-Rite Church (Lipovans)','Biserica Ortodoxă Rusă de Rit Vechi'),'Reformed':('Reformed Church in Romania','Biserica Reformată din România'),'Anglican':('Church of England – Diocese in Europe','Biserica Anglicană (Dieceza Europei)')}
cim_new=0;cim_m=0
for r in json.load(open(R+'cimec_geo.json')):
    if r['rel'] not in CF: excl.append((r['n'],r['rel'],'cimec')) if r['rel'] in ('Jehovah Witnesses',) else None;continue
    g=CF[r['rel']]
    if not r['ll'] and r['rel']=='Orthodox':
        sk,num=addr_key(r['a'])
        hit=[m for m in merged if 'cimec' not in m['srcs'] and m['g']=='O' and sk and addr_key(m.get('adr') or m.get('a') or '')==(sk,num)] if sk else []
        if not hit and sk:
            mm=re.search(r'\((?:com|ora[sș])\.?\s*([^)]+)\)',r['loc']);town=None if r['jud']=='Bucureşti' else (mm.group(1) if mm else re.sub(r'\s*\(.*','',r['loc'])).title()
            p=street_geocode(sk_full(r['a']),(44.4325,26.1039) if not town else TOWNPT.get(fold(town),(0,0)))
            if p:
                m=best_match(p[0],p[1],500,r['n'],{'O'},need_sim_beyond=0)
                if m: hit=[m]
        if hit:
            m=hit[0];cim_m+=1;m['srcs'].add('cimec');m['ids'].append('cimec:'+r['id'])
            if not m.get('a') and r['a']: m['a']=r['a']
        else: nog.append((r['n'],'register entry (Orthodox) not matched to a listed or mapped church'))
        continue
    if not r['ll']: nog.append((r['n'],'register entry without usable address'));continue
    la,lo=r['ll']
    if not inA(la,lo): nog.append((r['n'],'register address placed outside the area'));continue
    m=best_match(la,lo,{'address':200,'street':500,'locality':2500}[r['prec']],r['n'],{g} if g!='O' else {'O'},need_sim_beyond=(150 if r['prec']=='address' else 0))
    if m:
        cim_m+=1;m['srcs'].add('cimec');m['ids'].append('cimec:'+r['id'])
        if not m.get('den') or re.fullmatch(r'[a-z_;-]*',m.get('den') or ''):
            if g!='O' or not m.get('dirn'): m['den'],m['den_ro']=CDEN[r['rel']];m['ev']='national register of places of worship'
        if m['g'] in (None,'X'): m['g']=g
        if not m.get('a') and r['a']: m['a']=r['a']
    elif r['prec'] in ('address','street'):
        den,dro=CDEN[r['rel']]
        merged.append(dict(src='cimec',n='',n_dir=re.sub(r'\s*\(.*','',r['n']),la=la,lo=lo,g=g,w='',ids=['cimec:'+r['id']],a=r['a'],srcs={'cimec'},den=den,den_ro=dro,ev='national register of places of worship',prec=r['prec']));cim_new+=1
    else: nog.append((r['n'],'register gives only the village'))
print('cimec matched',cim_m,'added',cim_new)
# ---------- 4. Roman Catholic Archdiocese of Bucharest parish list
AC=json.load(open(R+'arcb_list.json'))['all']
for town,nm in AC:
    if not re.match(r'(București|1 Decembrie|Buftea|Chitila|Popești)',town): continue
    tk=toks(nm);best=None;bd=-1
    for m in merged:
        if m['g']!='C': continue
        s=len(tk&toks((m['n'] or '')+' '+(m.get('n_dir') or '')))
        if town!='București' and not re.search(norm(town.split('/')[0]).split()[0],norm(m['n']+' '+(m.get('a') or '')+' '+str(round(m['la'],2)))): pass
        if s>bd: best,bd=m,s
    if best and bd>0:
        best['srcs'].add('arcb');best['ids'].append('arcb:'+nm);best['den']='Roman Catholic Archdiocese of Bucharest';best['den_ro']='Arhiepiscopia Romano-Catolică de București';best['ev']='parish list'
        if not best.get('n_dir'): best['n_dir']=nm
    else: nog.append((nm+' ('+town+')','Catholic parish not matched to a mapped church'))
# ---------- 5. Overture Maps listings
OV=duckdb.connect().execute("select id,name,cat,confidence,websites,lo,la,operating_status from '/tmp/bu/raw/ov.parquet'").fetchall()
ov_m=0;ov_new=0
for oid,n,cat,conf,webs,lo,la,ops in OV:
    if not n or not inA(la,lo): continue
    if ops and ops!='open': continue
    if EXCL_NAME.search(n): excl.append((n,'name','overture'));continue
    if re.search(r'arhidieceza|arhiepiscopia|cultul|uniunea|conferin[țt]a|asocia[țt]ia|funda[țt]ia|organiza|activity centre|seminar|editura|libr[aă]ri|magazin|shop|cimitir|cemetery|catedrala neamului.*(santier)',n,re.I): continue
    w=(webs or [''])[0] or ''
    g=fam('',n)
    m=None;bd=1e9
    for x in merged:
        d=dist((la,lo),(x['la'],x['lo']))
        if d<60 or (d<300 and toks(n)&toks((x['n'] or '')+' '+(x.get('n_dir') or '')+' '+(x.get('hram') or ''))):
            if d<bd: m,bd=x,d
    if m:
        ov_m+=1;m['srcs'].add('ov');m['ids'].append('ov:'+oid[:12])
        if not m.get('w') and w and not re.search(r'facebook|youtube|youtu\.be|wikipedia|instagram',w): m['w']=w
        if m['g'] is None and g: m['g']=g
        if not m['n']: m['ov_n']=n
    elif cat=='christian_place_of_worship' and conf>=0.6 and g:
        merged.append(dict(src='ov',n=n,la=la,lo=lo,g=g,w=('' if re.search(r'facebook|youtube|youtu\.be|wikipedia|instagram',w) else w),ids=['ov:'+oid[:12]],a='',srcs={'ov'},den='',prec='listing'));ov_new+=1
print('overture matched',ov_m,'added',ov_new)
# ---------- 6. Wikidata (confirmation only)
WD={}
for b in json.load(open(R+'wd.json'))['results']['bindings']:
    q=b['i']['value'].rsplit('/',1)[1];c=re.findall(r'[-\d.]+',b['c']['value']);lo,la=float(c[0]),float(c[1])
    e=WD.setdefault(q,dict(q=q,n=b.get('iLabel',{}).get('value',''),en=b.get('en',{}).get('value',''),la=la,lo=lo,dis='dis' in b))
wd_m=0
for e in WD.values():
    if e['dis'] or not inA(e['la'],e['lo']): continue
    best=None;bd=1e9
    for m in merged:
        d=dist((e['la'],e['lo']),(m['la'],m['lo']))
        if (m.get('wd')==e['q']) or ((d<50 or (d<250 and toks(e['n'])&toks((m['n'] or '')+' '+(m.get('n_dir') or '')))) and d<bd): best,bd=m,(0 if m.get('wd')==e['q'] else d)
    if best:
        wd_m+=1;best['srcs'].add('wd');best['wd']=best.get('wd') or e['q']
        if not best.get('en') and e['en'] and e['en']!=e['n']: best['en']=e['en']
print('wikidata matched',wd_m)
for m in merged: m.pop('_dz',None)
json.dump(dict(cong=[dict(m,srcs=sorted(m['srcs'])) for m in merged],excl=excl,nog=nog),open(W+'churches0.json','w'),ensure_ascii=False,indent=0)
print('total',len(merged),collections.Counter(m['g'] for m in merged));print(collections.Counter(tuple(sorted(m['srcs'])) for m in merged).most_common(15))
