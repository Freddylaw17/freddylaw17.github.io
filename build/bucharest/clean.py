# clean the merged Bucharest-Ilfov list: drop hospital, cemetery, prison, military, school and palace chapels, wayside
# crosses, relic shrines and unnamed points unless a church body lists them; merge duplicates; set denominations EN/RO
import json,re,collections,math,unicodedata
import geopandas as gpd,pandas as pd
from shapely.geometry import Point
W='/tmp/bu/'
D=json.load(open(W+'churches0.json'));C=D['cong']
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326)
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',(s or '').lower()) if unicodedata.category(c)!='Mn')
def ar(c):
    p=Point(c['lo'],c['la']);h=U[U.contains(p)];return (h.n.iloc[0],h.dz.iloc[0]) if len(h) else (None,None)
def dist(a,b): return math.hypot((a['la']-b['la'])*111200,(a['lo']-b['lo'])*111320*0.714)
CHAPEL=re.compile(r'^\s*(capel|paraclis|troi|cruce|moa[șs]te|intrare|altar|clopotni)',re.I)
INST=re.compile(r'spital|cimitir|penitenciar|închisoare|inchisoare|militar|unitat|aeroport|liceu|colegiu|școal|scoal|universit|facult|palat|cazarm|azil|cămin|camin|institut|maternit|clinic|morg|crematori|jandarm|poli[țt]i',re.I)
JUNK=re.compile(r'social democrat|pivpiv',re.I)
NONMAIN=re.compile(r'nou ?apostolic|new apostolic|scna\.ro',re.I)
PFX=r'(strada|str|soseaua|sos|bulevardul|bd|bdul|blvd|calea|aleea|intrarea|splaiul|piata|drumul)\b\.?'
def akey(a):
    a=fold(a.split(',')[0] if ',' in a and re.search(r'\d',a.split(',')[0]) else a)
    m=re.match(r'\s*(?:'+PFX+r')?\s*([a-z .\-]+?)\s*(?:nr\.?\s*)?(\d+)',a)
    return (re.sub(r'[^a-z]','',m.group(2))[-10:],m.group(3)) if m else None
drop=[];keep=[]
for c in C:
    n=(c.get('n') or c.get('n_dir') or '').strip()
    body=bool(set(c['srcs'])-{'osm','wd','ov'})
    if JUNK.search(n+' '+(c.get('w') or '')): drop.append((n,'not a church (listing name or website)'));continue
    if NONMAIN.search(n+' '+(c.get('w') or '')): drop.append((n,'New Apostolic Church (left out as non-mainstream)'));continue
    if not body and INST.search(n): drop.append((n,'hospital, cemetery, prison, military, school or palace chapel'));continue
    if not body and CHAPEL.search(n): drop.append((n,'chapel, wayside cross or shrine that no church body lists as a parish or congregation'));continue
    if not n and not body:
        if c.get('g')=='O' and c.get('bld') in ('church','cathedral'): c['n']='';c['unnamed']=1
        else: drop.append(('(no name)','map point with no name and no listing'));continue
    if not body and c.get('g') is None and c.get('bld') not in ('church','cathedral') and not re.search(r'biseric|church|parohi|catedral|mănăstir|manastir|schit',fold(n)):
        drop.append((n,'map point with no church name or tradition'));continue
    key=re.sub(r'[^a-z]','',fold(n))
    dup=[k for k in keep if (k['g']==c['g'] or not c['g'] or not k['g']) and key and dist(k,c)<150 and re.sub(r'[^a-z]','',fold(k.get('n') or k.get('n_dir') or ''))==key]
    if dup:
        k=dup[0];k['ids']+=c['ids'];k['srcs']=sorted(set(k['srcs'])|set(c['srcs']))
        for f in ('w','a','den','g'):
            if not k.get(f) and c.get(f): k[f]=c[f]
        continue
    ak=akey(c.get('adr') or c.get('a') or '')
    dup=[k for k in keep if ak and k['g']==c['g'] and akey(k.get('adr') or k.get('a') or '')==ak and dist(k,c)<4000]
    if dup:
        k=dup[0];k['ids']+=c['ids'];k['srcs']=sorted(set(k['srcs'])|set(c['srcs']))
        if re.fullmatch(r'(biseric[aă]|capel[aă]|cas[aă] de rug[aă]ciune)?',fold(k.get('n') or '')) and c.get('n'): k['n']=c['n']
        continue
    keep.append(c)
TAG={'romanian_orthodox':('Romanian Orthodox Church','Biserica Ortodoxă Română'),'orthodox':('Romanian Orthodox Church','Biserica Ortodoxă Română'),
 'greek_orthodox':('Greek Orthodox (Ecumenical Patriarchate)','Biserica Ortodoxă Greacă'),'armenian_apostolic':('Armenian Apostolic Church','Biserica Armeană Apostolică'),
 'coptic_orthodox':('Coptic Orthodox Church','Biserica Ortodoxă Coptă'),'baptist':('Baptist','Baptistă'),'pentecostal':('Pentecostal','Penticostală'),
 'neo-pentecostal':('Charismatic / neo-Pentecostal','Harismatică / neopenticostală'),'evangelical':('Evangelical','Evanghelică'),'brethren':('Christian Brethren (Creștini după Evanghelie)','Biserica Creștină după Evanghelie'),
 'free_evangelical':('Free Evangelical','Evanghelică liberă'),'methodist':('Methodist','Metodistă'),'anglican':('Church of England (Diocese in Europe)','Biserica Anglicană'),
 'protestant':('Protestant','Protestantă'),'christian':('Christian (no denomination stated)','Creștină (denominație nedeclarată)'),
 'greek_catholic':('Romanian Church United with Rome, Greek-Catholic','Biserica Română Unită cu Roma, Greco-Catolică'),
 'roman_catholic':('Roman Catholic Church','Biserica Romano-Catolică'),'catholic':('Roman Catholic Church','Biserica Romano-Catolică'),
 'seventh_day_adventist':('Seventh-day Adventist Church','Biserica Adventistă de Ziua a Șaptea'),'adventist':('Seventh-day Adventist Church','Biserica Adventistă de Ziua a Șaptea')}
FAMD={'O':('Romanian Orthodox Church','Biserica Ortodoxă Română'),'C':('Roman Catholic Church','Biserica Romano-Catolică'),'G':('Romanian Church United with Rome, Greek-Catholic','Biserica Română Unită cu Roma, Greco-Catolică'),
 'P':('Baptist','Baptistă'),'T':('Pentecostal','Penticostală'),'D':('Seventh-day Adventist Church','Biserica Adventistă de Ziua a Șaptea'),'A':('Church of England (Diocese in Europe)','Biserica Anglicană'),
 'L':('Lutheran or Reformed','Luterană sau reformată'),'V':('Evangelical','Evanghelică'),'E':('Other Orthodox or Oriental church','Altă biserică ortodoxă sau orientală')}
NAMED=[(r'stil vechi','E','Old Calendar Orthodox Church (not in communion with the Romanian Orthodox Church)','Biserica Ortodoxă de Stil Vechi'),(r'lipovene|rit vechi|staroveri','E','Russian Orthodox Old-Rite Church (Lipovan)','Biserica Ortodoxă de Rit Vechi (lipoveni)'),
 (r'armean|armenian','E','Armenian Apostolic Church','Biserica Armeană Apostolică'),(r'copt','E','Coptic Orthodox Church','Biserica Ortodoxă Coptă'),
 (r'\bgreac|greek orth|ortodox[aă] greac','E','Greek Orthodox (Ecumenical Patriarchate)','Biserica Ortodoxă Greacă'),(r'biserica bulgar','E','Bulgarian Orthodox Church','Biserica Ortodoxă Bulgară'),
 (r'luteran|lutheran','L','Evangelical Lutheran Church','Biserica Evanghelică Luterană'),(r'evanghelic[aă] c\.?\s*a|augustan','L','Evangelical Church of the Augsburg Confession in Romania','Biserica Evanghelică C.A. din România'),
 (r'reformat|reformed|calvin','L','Reformed Church in Romania','Biserica Reformată din România'),
 (r'dup[aă] evanghelie','V','Christian Brethren (Creștini după Evanghelie)','Biserica Creștină după Evanghelie'),(r'evanghelic[aă] rom[aâ]n','V','Romanian Evangelical Church','Biserica Evanghelică Română'),
 (r'baptist','P','Baptist Union of Romania','Uniunea Bisericilor Creștine Baptiste din România'),(r'penticostal|pentecostal','T','Pentecostal Union of Romania (Cultul Penticostal)','Cultul Creștin Penticostal din România'),
 (r'advent','D','Seventh-day Adventist Church in Romania','Biserica Adventistă de Ziua a Șaptea din România'),(r'^biserica\W*(cu hramul\W*)?(pogor|izvorul)','O','Romanian Orthodox Church','Biserica Ortodoxă Română'),(r'oastea domnului','O','Romanian Orthodox Church (Lord’s Army fellowship)','Biserica Ortodoxă Română (Oastea Domnului)')]
for c in keep:
    c['ar'],c['dz']=ar(c);n=fold((c.get('n') or '')+' '+(c.get('n_dir') or ''))
    d=c.get('den') or ''
    if d and not re.fullmatch(r'[a-z_;\-]+',d): c.setdefault('ev','church body list');c.setdefault('den_ro',d);continue
    for rx,g,en,ro in NAMED:
        if re.search(rx,n): c['g'],c['den'],c['den_ro'],c['ev']=g,en,ro,'name';break
    else:
        if d in TAG: c['den'],c['den_ro']=TAG[d];c['ev']='OpenStreetMap denomination tag'
        elif c.get('g') in FAMD: c['den'],c['den_ro']=FAMD[c['g']];c['ev']='name or listing category'
        else: c['den'],c['den_ro'],c['ev']='','',''
    if c['g']=='O' and c['den']=='Romanian Orthodox Church' and c['dz']: c['den']+=' – Archdiocese of Bucharest';c['den_ro']+=' – Arhiepiscopia Bucureștilor'
    if not c.get('g'): c['g']='X'
print('kept',len(keep),'dropped',len(drop));print(collections.Counter(c['g'] for c in keep));print(collections.Counter(x[1] for x in drop))
for c in keep:
    if c['g']=='X': print('X',c['n'],c['srcs'],c.get('a'),c.get('w'))
json.dump(dict(cong=keep,drop=drop,excl=D['excl'],nog=D['nog']),open(W+'churches1.json','w'),ensure_ascii=False,indent=0)
