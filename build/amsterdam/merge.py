import json,re,math,collections,sys
sys.path.insert(0,'/tmp/ams/build')
from geo import geocode,geofree
from fam import fam,excluded
from shapely.geometry import shape,Point
from shapely.ops import unary_union
W=json.load(open('/tmp/ams/raw/g_wijken.json'))['features']
AREA=unary_union([shape(f['geometry']) for f in W]).buffer(0)
def inA(la,lo): return AREA.buffer(0.0005).contains(Point(lo,la))
def dist(a,b): return math.hypot((a['la']-b['la'])*111200,(a['lo']-b['lo'])*68000)
def norm(n): return re.sub(r'[^a-z0-9]','',re.sub(r'\b(kerk|church|amsterdam|de|het|the|gemeente|parochie|sint|st|heilige|h)\b','',n.lower().replace('-',' ')))
ODEN={'roman_catholic':'C','catholic':'C','old_catholic':'K','coptic_catholic':'C','protestant':'P','reformed':'R','lutheran':'L','mennonite':'M','baptist':'B','pentecostal':'T','evangelical':'F','salvation_army':'S','anglican':'E','orthodox':'O','syriac_orthodox':'O','russian_orthodox':'O','greek_orthodox':'O','coptic_orthodox':'O','armenian_apostolic':'O','ethiopian_orthodox':'O','romanian_orthodox':'O','serbian_orthodox':'O','methodist':'W','seventh_day_adventist':'A','adventist':'A','brethren':'F','moravian':'V','ecumenical':'I','christian':None,'nondenominational':'I','protestant (vrijzinnig)':'P','remonstrant':'P','charismatic':'T'}
C=[]
# 1 OSM
ex=[]
for k,i,la,lo,t in json.load(open('/tmp/ams/osm_pow.json')):
    if not inA(la,lo): continue
    n=t.get('name') or ''
    den=t.get('denomination','')
    if excluded(n,den,t.get('operator',''),t.get('website',''),t.get('religion','')) or re.search(r'temple|mandir|gurdwara|moskee',n,re.I): ex.append((n,den));continue
    if not n: n={'C':'Catholic church','P':'Protestant church'}.get(ODEN.get(den),'Church')
    C.append(dict(n=n,g=ODEN.get(den) or fam(n,t.get('operator','')),la=la,lo=lo,src=['osm'],osm=f'{ {"n":"node","w":"way","r":"relation"}[k]}/{i}',w=t.get('website') or t.get('contact:website') or '',den=den,addr=(t.get('addr:street','')+' '+t.get('addr:housenumber','')).strip(),pc=t.get('addr:postcode',''),p='building',dir=[]))
print('osm',len(C),'excluded',ex)
# 2 directories
def attach(e,src):
    if not e.get('la'): return 'noaddr'
    if not inA(e['la'],e['lo']): return 'outside'
    best=None
    for c in C:
        d=dist(c,e)
        nm=norm(c['n'])==norm(e['n']) or (len(norm(e['n']))>3 and norm(e['n']) in norm(c['n'])) or (len(norm(c['n']))>3 and norm(c['n']) in norm(e['n']))
        if (d<80 and nm) or (d<300 and norm(c['n'])==norm(e['n'])) or (d<35 and not [x for x in c['dir'] if x!='wiki']) or (src=='wiki' and d<45):
            if best is None or d<best[0]: best=(d,c)
    if best and src not in best[1]['dir']:
        c=best[1]
        # same building, different congregation names -> keep separate unless names agree or OSM/known duplicates
        nm_ok=norm(c['n'])==norm(e['n']) or (len(norm(e['n']))>3 and norm(e['n']) in norm(c['n'])) or (len(norm(c['n']))>3 and norm(c['n']) in norm(e['n'])) or not [x for x in c['dir'] if x!='wiki'] or src=='wiki'
        if nm_ok:
            c['dir'].append(src);c['src']=sorted(set(c['src'])|{src})
            if not c['w'] and e.get('w'): c['w']=e['w']
            samen=norm(c['n'])==norm(e['n']) or (len(norm(e['n']))>3 and norm(e['n']) in norm(c['n'])) or (len(norm(c['n']))>3 and norm(c['n']) in norm(e['n']))
            if src!='wiki' and not samen:
                c['cong']=c.get('cong',[])+[(e['n'],e['g'],src,e.get('w',''))];c['dir'].remove(src);c['src']=sorted(set(c['src'])-{src}) if src not in c['dir'] else c['src']
                return 'matched'
            if src!='wiki' and e['g']!='I' and (c['g'] in ('I',None) or (c['g']=='P' and e['g'] not in ('P','T','F'))): c['g']=e['g']
            if src=='wiki' and c['g'] in ('I',None) and e['g']!='I': c['g']=e['g']
            if 'osm' in c['src'] and len(c['src'])==2 and len(e['n'])>len(c['n']) and c['n'] in ('Church','Protestant church','Catholic church'): c['n']=e['n']
            return 'matched'
    C.append(dict(n=e['n'],g=e['g'],la=e['la'],lo=e['lo'],src=[src],osm='',w=e.get('w',''),den='',addr=e['addr'].split(',')[0],pc=re.findall(r'\d{4}[A-Z]{2}',e['addr'])[0] if re.findall(r'\d{4}[A-Z]{2}',e['addr']) else '',p='address',dir=[src],pconly=e.get('pconly',0)))
    return 'new'
KTN={'Oudekerkgemeenschap':None,'(Noorderkerk), Noorderkerk':None,'(Evangelisatiepost), Bijbelcentrum Bij Simon de Looier':'Bijbelcentrum Bij Simon de Looier (Gereformeerde Gemeenten)','Citykerk':None,'wijkgemeente Muiderkerk':None,'Amsterdam':'Gereformeerde Gemeente Amsterdam','(Osdorp-Sloten), De Opgang':None,'De Binnenwaai) (Kerk op IJburg':None,'Weesp-Driemond':'Protestantse Gemeente Weesp-Driemond','Herv. Kerk':'Hervormde Gemeente Weesp','OAZ gebouw':'Evangelische Gemeente Weesp','De Verbinding':None,'Westerkerk':None,'Jeruzalemkerk':None,'Elthetokerk':None,'Nieuwendammerkerk':None,'Regenbooggemeente':None,'Oosterparkkerk':None,'Amsterdam-Zunderdorp':'Protestantse Gemeente Zunderdorp','De Bron':'CGK De Bron Nieuw-West','Amstelgemeente':'CGK Amstelgemeente','Hoop voor Noord':'CGK Hoop voor Noord','Oude Lutherse Kerk':None,'Diensten met Belangstellenden (DmB), Engelse Kerk':'Diensten met Belangstellenden (English Reformed Church, Begijnhof)'}
st=collections.Counter()
for e in json.load(open('/tmp/ams/dir_all.json')):
    if e['src']=='kt':
        if e['n'] in KTN and KTN[e['n']] is None:
            # duplicates of PKA/other entries: still attach as a source
            pass
        elif e['n'] in KTN: e['n']=KTN[e['n']]
    if e.get('la') and e.get('pconly') and e['src']=='pka' and e['n'] in('De Ark Noord','Zinnig Noord'):
        g=geocode('1034AA','Aakstraat 60');e.update(la=g['la'],lo=g['lo'],addr=g['addr']) if g else None
    e['addr']=e.get('addr') or ''
    st[attach(e,e['src'])]+=1
print('dir',st)
# 3 Wikipedia list: churches still in church use
BAD=re.compile(r'muziek|debat|bedrijf|denksport|kunst|gesloopt|buiten gebruik|moskee|museum|woning|appartement|cultureel|sportschool|universiteit|aula|archief|concertzaal|bank|studio|uitgaans|tentoonstelling|medisch|congres|buurtcentrum|kantoor|hotel|restaurant|bibliotheek|theater|school|synagoge|tempel|boeddh|hindoe',re.I)
wk=collections.Counter()
for n,a,sd,orig,cur,*_ in json.load(open('/tmp/ams/wiki_rows.json')):
    use=orig if cur.lower().startswith('onveranderd') else cur
    if BAD.search(cur) and not re.search(r'sinds \d{4}: (armeens|syrisch|koptisch|leger|pinkster|maranatha|chinese|molukse|engelse|engelstalige|portugees|kerk)',cur,re.I) : wk['notchurch']+=1;continue
    if excluded(use) or (cur.lower().startswith('onveranderd') and excluded(n)): wk['excluded']+=1;print('wiki-excl',n,use[:60]);continue
    street=re.sub(r'\s*\(.*?\)','',a).split(';')[0].split('/')[0].strip()
    g=geofree(street+' Amsterdam') if street else None
    if not g: wk['nogeo']+=1;print('nogeo',n,a);continue
    e=dict(n=n,g=fam(use) if fam(use)!='I' else fam(orig) if fam(orig)!='I' else fam(n),la=g['la'],lo=g['lo'],addr=g['addr'],w='')
    r=attach(e,'wiki');wk[r]+=1
    if r=='new': print('wiki-new',n,'|',use[:70],'|',g['addr'])
print('wiki',wk)
# split congregations sharing a building
OV={'Safehaven Church':'F','Onze Lieve Vrouwe Kapel':'C'}
NEW=[]
for c in C:
    if c['n'] in OV: c['g']=OV[c['n']]
    if c['osm']=='way/1278457736': c['n']='Maarten Lutherkerk'
    cs=c.pop('cong',[])
    if not cs: continue
    bld=c['n']
    if c['src']==['osm'] or c['src']==['osm','wiki']:
        n,g,s,w=cs.pop(0);c.update(n=n,g=g,bld=bld,dir=[s],src=sorted(set(c['src'])|{s}),w=c['w'] or w)
    for n,g,s,w in cs:
        NEW.append(dict(c,n=n,g=g,src=[s],dir=[s],osm='',w=w,bld=bld,p='building' if c['p']=='building' else 'address'))
C+=NEW
C=[c for c in C if c['n']!='Onze-Lieve-Vrouwe Kapel (OLVG)']
# drop duplicate congregations listed twice (kerktijden copies of PKA entries at another address)
drop=[]
for c in C:
    if c['src'] in (['kt'],['kt','wiki']) and any(o is not c and (norm(o['n'])==norm(c['n']) or (len(norm(o['n']))>3 and norm(o['n']) in norm(c['n'])) or (len(norm(c['n']))>3 and norm(c['n']) in norm(o['n']))) and len(o['src'])>=1 for o in C): drop.append(c)
print('drop dup',[c['n'] for c in drop]);C=[c for c in C if c not in drop]
json.dump(C,open('/tmp/ams/churches0.json','w'),ensure_ascii=False,indent=0)
print(len(C),collections.Counter(c['g'] for c in C),collections.Counter(tuple(c['src']) for c in C).most_common())
