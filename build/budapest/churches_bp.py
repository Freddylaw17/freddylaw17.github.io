# Budapest churches: merge OpenStreetMap, the miserend.hu Catholic Mass-times directory, the Lutheran Church in Hungary
# church list, the Seventh-day Adventist congregation finder, Overture Maps listings and Wikidata (confirmation only);
# classify family and denomination; leave out non-mainstream groups and non-church points.
import json,re,math,collections,unicodedata
import geopandas as gpd,pandas as pd,duckdb
from shapely.geometry import Point
from shapely.prepared import prep
W='/tmp/bp/';R=W+'raw/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326);MO=prep(U.union_all())
def inA(la,lo): return MO.contains(Point(lo,la))
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',(s or '').lower()) if unicodedata.category(c)!='Mn')
def norm(s): return re.sub(r'[^0-9a-z ]',' ',fold(s))
STOP=set('templom temploma templomnak egyhaz egyhazkozseg egyhazkozsegi gyulekezet gyulekezete gyulekezeti plebania plebaniatemplom kapolna kapolnaja szent szuz boldog budapest budapesti katolikus romai reformatus evangelikus church kerulet ter utca the and of es'.split())
def toks(s): return {t[:6] for t in norm(s).split() if len(t)>2 and t not in STOP}
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*math.cos(math.radians(47.5)))
EXCL_DEN={'jehovahs_witness','mormon','latter_day_saints','christian_science','unification','unitarian','spiritist','new_apostolic','bible_students','scientology'}
NONX=re.compile(r'izraelita|zsid[oó]|hitk[oö]zs[eé]g|buddh|krisna|hindu|iszl[aá]m|muszlim|mecset|zsinag',re.I)
EXCL_NAME=re.compile(r'jehova|kir[aá]lys[aá]g ?terem|jw\.org|utols[oó] napok szentjei|latter-day|mormon|unit[aá]rius|unitarian|[uú]japostoli|new apostolic|krisztusi tudom|christian science|szcientol|scientolog|egyes[ií]t[eé]s egyh|unification|bibliakutat',re.I)
def fam(den,name,extra=''):
    d=(den or '').lower();n=norm(name)+' '+norm(extra)
    if 'advent' in d or 'advent' in n: return 'D'
    if d in('greek_catholic','armenian_catholic','coptic_catholic','byzantine_catholic') or re.search(r'gorogkatolikus|gorog katolikus|greek catholic',n): return 'G'
    if d in('roman_catholic','catholic','latin') or re.search(r'katolikus|catholic|plebania|ferences|jezsuita|piarista|domonkos|karmelita|ciszterci|bencés|bences|szaleziani|kapucinus|premontrei|pauli',n): return 'C'
    if 'orthodox' in d or d in('armenian_apostolic','coptic_orthodox') or re.search(r'ortodox|orthodox|pravoslav|szerb templom|orosz templom|roman templom|gorog templom|bolgar templom|ortodox',n): return 'O'
    if d=='reformed' or d=='presbyterian' or re.search(r'reformatus|reformed|kalvin|presbyterian',n): return 'R'
    if d=='lutheran' or re.search(r'evangelikus|lutheran|luther',n): return 'L'
    if 'baptist' in d or 'baptista' in n or 'baptist' in n: return 'P'
    if 'methodist' in d or 'metodista' in n or 'methodist' in n: return 'M'
    if d in('pentecostal','neo-pentecostal','charismatic','apostolic') or re.search(r'punkosd|pentecost|hit gyulekezet|faith church|karizmat|charismat|apostoli egyhaz|isten gyulekezete|elim|vineyard|hillsong|gyulekezet hit',n): return 'T'
    if 'anglican' in d or 'anglican' in n or 'church of england' in n: return 'A'
    if d in('evangelical','brethren','free_evangelical','protestant','christian','nazarene','free_church','salvation_army') or re.search(r'szabadegyhaz|keresztyen testverek|nazarenus|udvhadsereg|salvation army|evangeliumi|international church|kozosseg|keresztény|kereszteny',n): return 'V'
    return None
out=[];excl=[]
# ---------- 1. OpenStreetMap
for k,i,la,lo,t in json.load(open(W+'osm_pow.json')):
    if not inA(la,lo): continue
    n=t.get('name') or t.get('name:hu') or '';den=(t.get('denomination','') or '').split(',')[0].strip()
    if den in EXCL_DEN or EXCL_NAME.search(n+' '+t.get('operator','')): excl.append((n,den or 'name','osm'));continue
    if t.get('disused') or t.get('abandoned') or 'disused:amenity' in t or t.get('construction') or t.get('building')=='construction': excl.append((n,'disused or under construction','osm-skip'));continue
    out.append(dict(src='osm',n=n,la=la,lo=lo,g=fam(den,n,t.get('operator','')+' '+t.get('denomination','')),w=t.get('website') or t.get('contact:website') or '',den=den,ids=['osm:%s%s'%(k,i)],
        a=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),wd=t.get('wikidata',''),bld=t.get('building',''),en=t.get('name:en',''),
        mis=re.findall(r'\d+',t.get('url:miserend',''))[-1:] ,srcs={'osm'}))
print('osm kept',len(out),'excluded',len(excl))
merged=out
def best_match(la,lo,rad,name,fams,need_sim_beyond=120):
    tk=toks(name);best=None;bs=None
    for m in merged:
        if fams and m['g'] not in fams and m['g'] is not None: continue
        d=dist((la,lo),(m['la'],m['lo']))
        if d>rad: continue
        sim=len(tk&toks((m['n'] or '')+' '+(m.get('n_dir') or '')))
        if d>need_sim_beyond and sim==0: continue
        sc=(sim>0,-d)
        if bs is None or sc>bs: best,bs=m,sc
    return best
nog=[]
# ---------- 2. miserend.hu (Catholic and Greek Catholic Mass times, kept by the Hungarian Catholic community)
MIS=[t for t in json.load(open(R+'miserend.json')) if inA(t['lat'],t['lon'])]
mm=0;mn=0;BYMIS={m['mis'][0]:m for m in merged if m.get('mis')}
for t in MIS:
    nm=t['nev'];alt=(t.get('ismertnev') or '').replace(';',' ')
    g='G' if re.search(r'g[öo]r[öo]gkatolikus|görög',nm+' '+alt,re.I) else 'C'
    m=BYMIS.get(str(t['id'])) or best_match(t['lat'],t['lon'],150,nm+' '+alt,{'C','G'},need_sim_beyond=60)
    link=next((l for l in t.get('links') or [] if not re.search(r'facebook|gmail|youtube',l)),'')
    if m:
        mm+=1;m['srcs'].add('mis');m['ids'].append('mis:%s'%t['id']);m['n_dir']=nm
        if m['g'] is None: m['g']=g
        if not m.get('w') and link: m['w']=link
    else:
        merged.append(dict(src='mis',n=nm,la=t['lat'],lo=t['lon'],g=g,w=link,ids=['mis:%s'%t['id']],a='',srcs={'mis'},den='',prec='address',n_dir=nm));mn+=1
print('miserend in area',len(MIS),'matched',mm,'added',mn)
# ---------- 3. Lutheran Church in Hungary church list (evangelikus.hu)
lm=0;ln=0
for x in json.load(open(R+'lutheran.json')):
    if not inA(x['lat'],x['lng']): continue
    t=x['title'];a=re.sub(r'^[^,]*,\s*','',t);a=re.sub(r'^(Budapest\.?|Bp\.)\s*,?\s*|\d{4}\s+Budapest,?\s*','',a).strip(' ,')
    m=best_match(x['lat'],x['lng'],150,t,{'L'},need_sim_beyond=150)
    if m:
        lm+=1;m['srcs'].add('evl');m['ids'].append('evl:'+t[:40])
        if not m.get('a'): m['a']=a
        m['g']='L'
    else:
        nm=t.split(',')[0]
        if re.fullmatch(r'(evang[eé]likus )?templom',nm,re.I): nm='Evangélikus templom'
        merged.append(dict(src='evl',n=nm,la=x['lat'],lo=x['lng'],g='L',w='',ids=['evl:'+t[:40]],a=a,srcs={'evl'},den='lutheran',prec='address'));ln+=1
print('lutheran matched',lm,'added',ln)
# ---------- 4. Seventh-day Adventist congregation finder (gyulekezetek.adventista.hu)
sm=0;sn=0
for x in json.load(open(R+'sda.json')):
    if not x['ll']: continue
    la,lo=float(x['ll'][0][0]),float(x['ll'][0][1])
    if not inA(la,lo): continue
    a=re.sub(r',\s*\d{4} Budapest$','',x['adr']);a=re.sub(r'^[IVX]+\.,\s*','',a)
    m=best_match(la,lo,200,x['n'],{'D'},need_sim_beyond=0)
    nm=re.sub(r'^Budapest\s*[–-]\s*','',x['n']).replace('gyülekezet','Gyülekezet')
    if not re.search('advent',nm,re.I): nm=nm.replace('Gyülekezet','Adventista Gyülekezet')
    if m:
        sm+=1;m['srcs'].add('sda');m['ids'].append('sda:'+nm);m['g']='D';m['n_dir']=nm
        if not m.get('a'): m['a']=a
    else:
        merged.append(dict(src='sda',n=nm,la=la,lo=lo,g='D',w='',ids=['sda:'+nm],a=a,srcs={'sda'},den='seventh_day_adventist',prec='address'));sn+=1
print('adventist matched',sm,'added',sn)
# ---------- 5. Overture Maps listings
OV=duckdb.connect().execute(f"select id,name,cat,confidence,websites,lo,la,operating_status,basic_category from '{R}ov.parquet'").fetchall()
ov_m=0;ov_new=0
OVJUNK=re.compile(r'hivatal|1sz[aá]zal[eé]k|sz[oö]vets[eé]g|choir|living stones|romjai|gyermek|vide[oó]|cig[aá]nymisszi|parókia$|parokia$|achurchnearyou|sv[aá]bhegy \(',re.I)
NONCH=re.compile(r'egyh[aá]zmegye|f[oő]egyh[aá]zmegy|egyh[aá]zker[uü]let|zsinat|alap[ií]tv[aá]ny|egyes[uü]let|iroda|kiad[oó]|k[oö]nyvesbolt|bolt|shop|iskola|gimn[aá]zium|[oó]voda|teol[oó]gi|f[oő]iskola|egyetem|koll[eé]gium|temet[oő]|cemetery|otthon|k[oö]zpont|szeretetszolg|karitasz|caritas|m[uú]zeum|r[aá]di[oó]|t[aá]bor|szolg[aá]lat$|misszi[oó]s',re.I)
for oid,n,cat,conf,webs,lo,la,ops,bc in OV:
    if not n or not inA(la,lo): continue
    if ops and ops!='open': continue
    if cat in ('jewish_place_of_worship','buddhist_place_of_worship','muslim_place_of_worship','hindu_place_of_worship','religious_school','jehovahs_witness_place_of_worship'): continue
    if EXCL_NAME.search(n): excl.append((n,'name','overture'));continue
    w=(webs or [''])[0] or ''
    if EXCL_NAME.search(w): excl.append((n,'website','overture'));continue
    g=fam({'roman_catholic_place_of_worship':'roman_catholic','baptist_place_of_worship':'baptist','pentecostal_place_of_worship':'pentecostal','anglican_or_episcopal_place_of_worship':'anglican','protestant_place_of_worship':'protestant'}.get(cat,''),n,w)
    m=None;bd=1e9
    for x in merged:
        d=dist((la,lo),(x['la'],x['lo']))
        if d<60 or (d<300 and toks(n)&toks((x['n'] or '')+' '+(x.get('n_dir') or ''))):
            if d<bd: m,bd=x,d
    if m:
        ov_m+=1;m['srcs'].add('ov');m['ids'].append('ov:'+oid[:12])
        if not m.get('w') and w and not re.search(r'facebook|youtube|youtu\.be|wikipedia|instagram',w): m['w']=w
        if m['g'] is None and g: m['g']=g
        if not m['n']: m['ov_n']=n
    elif cat in ('christian_place_of_worship','roman_catholic_place_of_worship','baptist_place_of_worship','pentecostal_place_of_worship','protestant_place_of_worship','anglican_or_episcopal_place_of_worship','place_of_worship','religious_organization') and conf>=0.6 and g and not NONCH.search(n) and not NONX.search(n+' '+w) and not OVJUNK.search(n) \
         and g not in ('C','G','L') and (cat!='religious_organization' or re.search(r'gy[uü]lekezet|church|k[oö]z[oö]ss[eé]g|egyh[aá]z|centrum',n,re.I)) \
         and not any(x['g']==g and dist((la,lo),(x['la'],x['lo']))<(500 if g in 'RO' else 150) and (g in 'RO' or toks(n)&toks(x['n'] or '')) for x in merged) \
         and not any(x['src']=='ov' and norm(x['n'])==norm(n) and dist((la,lo),(x['la'],x['lo']))<3000 for x in merged):
        merged.append(dict(src='ov',n=n,la=la,lo=lo,g=g,w=('' if re.search(r'facebook|youtube|youtu\.be|wikipedia|instagram',w) else w),ids=['ov:'+oid[:12]],a='',srcs={'ov'},den='',prec='listing',ovcat=cat));ov_new+=1
print('overture matched',ov_m,'added',ov_new)
# ---------- 6. Wikidata (confirmation only)
WD={}
for b in json.load(open(R+'wd.json'))['results']['bindings']:
    q=b['i']['value'].rsplit('/',1)[1];c=re.findall(r'[-\d.]+',b['c']['value']);lo,la=float(c[0]),float(c[1])
    WD.setdefault(q,dict(q=q,n=b.get('iLabel',{}).get('value',''),en=b.get('en',{}).get('value',''),la=la,lo=lo,dis='dis' in b))
wd_m=0
for e in WD.values():
    if e['dis'] or not inA(e['la'],e['lo']): continue
    best=None;bd=1e9
    for m in merged:
        d=dist((e['la'],e['lo']),(m['la'],m['lo']))
        if m.get('wd')==e['q']: best,bd=m,0;break
        if (d<50 or (d<250 and toks(e['n'])&toks((m['n'] or '')+' '+(m.get('n_dir') or '')))) and d<bd: best,bd=m,d
    if best:
        wd_m+=1;best['srcs'].add('wd');best['wd']=best.get('wd') or e['q']
        if not best.get('en') and e['en'] and e['en']!=e['n'] and not re.fullmatch(r'Q\d+',e['en']): best['en']=e['en']
print('wikidata matched',wd_m)
for m in merged: m.pop('mis',None)
json.dump(dict(cong=[dict(m,srcs=sorted(m['srcs'])) for m in merged],excl=excl,nog=nog),open(W+'churches0.json','w'),ensure_ascii=False,indent=0)
print('total',len(merged),collections.Counter(m['g'] for m in merged));print(collections.Counter(tuple(sorted(m['srcs'])) for m in merged).most_common(15))
print(collections.Counter(x[1] for x in excl))
