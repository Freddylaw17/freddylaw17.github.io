import json,csv,re
from pypinyin import lazy_pinyin
D='../data/'; S='../site/'
def rd(fn): return list(csv.DictReader(open(D+fn,encoding='utf-8-sig')))
adm=json.load(open(D+'osm/admin.json'))
en_osm={e['tags'].get('name'):e['tags'].get('name:en','') for e in adm['elements']}
alias={'小漠镇':'小漠街道','赤石镇':'赤石街道','鹅埠镇':'鹅埠街道'}
DEN={'罗湖区':'Luohu District','福田区':'Futian District','南山区':'Nanshan District','宝安区':"Bao'an District",'龙岗区':'Longgang District','盐田区':'Yantian District','龙华区':'Longhua District','坪山区':'Pingshan District','光明区':'Guangming District','大鹏新区':'Dapeng New District','深汕合作区':'Shenshan Special Cooperation Zone'}
def py(s): return ''.join(lazy_pinyin(s)).capitalize() if s else ''
def street_en(n):
    if n.endswith('镇'): return py(n[:-1])+' Town'
    e=en_osm.get(alias.get(n,n),'')
    e=re.sub(r'\s*Sub-?[Dd]istrict$','',e).strip() or py(n[:-2])
    return e+' Subdistrict'
CATH={'天主教深圳圣安多尼堂':"St Anthony's Church",'天主教圣家堂':'Holy Family Church','盐田区天主教活动处所':'Yantian Catholic Mass Centre',
 '天主教小德兰国际教堂':'St Thérèse International Church','天主教坂田堂':'Bantian Catholic Church','天主教宝安堂':"Bao'an Catholic Church (Christ the King)",
 '天主教深圳圣保禄堂':"St Paul's Church",'龙华天主堂':'Longhua Catholic Church','龙岗区天主教堂':'Longgang Catholic Church','天主堂':'Catholic Church'}
def church_en(n,rel,dist):
    if n in CATH:
        e=CATH[n]
        if n=='天主堂': e=py(dist.replace('区','').replace('深圳市',''))+' Catholic Church'
        return e
    core=re.sub(r'^(深圳市|深圳)?(宝安区|龙岗区|盐田区|龙岗区)?','',n)
    core=re.sub(r'^主丰盛教会\(基督教美年堂\)$','基督教美年堂',core)
    core=core.replace('基督教','').replace('(位置以邻近地点推定)','')
    core=re.sub(r'(聚会点|会堂|教会|教堂|福音堂|堂|新堂)$','',core)
    suf={'聚会点':' Meeting Point'}.get(n[-3:],' Church')
    if n.endswith('新堂'): suf=' New Church'
    if n.endswith('福音堂'): suf=' Gospel Hall'
    return (py(core) or 'Christian')+suf
cen=[r for r in rd('streets_census2020.csv') if '深汕' not in r['district_zh']]; acc={}
for r in rd('streets_church_access_v2.csv'):
    r['churches_per_100k']=round(int(r['churches_in_street'])/int(r['pop2020'])*1e5,2); r['pct_beyond_1km']=r['pct_beyond_1km_walk']
    r['access_3km_per_100k']=r['access_3km_walk_per_100k']; r['church_access_index']=r['building_access_index']; acc[r['name_zh']]=r
exp={r['name_zh']:r for r in rd('streets_expected_christians.csv')}
geo=json.load(open(D+'boundaries_osm_2026-11-26.geojson'))
geo['features']=[f for f in geo['features'] if f['properties']['district_zh']!='深汕合作区']
area={f['properties']['name_zh']:f['properties']['area_km2'] for f in geo['features']}
streets=[]
for r in cen:
    n=r['name_zh']; a=acc.get(n,{})
    streets.append(dict(n=n,e=street_en(n) if r['level']=='street' else DEN[n],lv=r['level'],d=r['district_zh'],de=DEN[r['district_zh']],
      pop=int(r['pop2020']),area=area[n],dens=round(int(r['pop2020'])/area[n]),
      p014=float(r['pct0_14']),p60=float(r['pct60p']),p65=float(r['pct65p']),hk=float(r['pct_hukou_elsewhere']),op=float(r['pct_out_province']),
      house=float(r['housing_m2_per_hh']),sr=float(r['sex_ratio']),
      ch=int(a.get('churches_in_street',0)) if a else None,cp=float(a['churches_per_100k']) if a else None,
      b1=float(a['pct_beyond_1km']) if a else None,a3=float(a['access_3km_per_100k']) if a else None,
      idx=float(a['church_access_index']) if a else None,rk=int(a['rank']) if a else None,
      rmin=int(a['rank_min']) if a else None,rmax=int(a['rank_max']) if a else None,
      b8=float(a['pct_beyond_800m_walk']) if a else None,mw=float(a['mean_walk_km_nearest']) if a else None,
      ex=int(exp[n]['expected_christians']),exo=float(exp[n]['from_other_provinces_share'])))
# district aggregates for church measures
for s in streets:
    if s['lv']=='district':
        ss=[x for x in streets if x['lv']=='street' and x['d']==s['n']]
        s['ch']=sum(x['ch'] for x in ss); s['cp']=round(s['ch']/s['pop']*1e5,2)
        s['b1']=round(sum(x['b1']*x['pop'] for x in ss)/s['pop'],1)
        s['b8']=round(sum(x['b8']*x['pop'] for x in ss)/s['pop'],1); s['mw']=round(sum(x['mw']*x['pop'] for x in ss)/s['pop'],2)
for s in streets: s['epc']=round(s['ex']/s['ch']) if s.get('ch') else None
# dense ranks for ties
vals=sorted({x['idx'] for x in streets if x['lv']=='street'},reverse=True)
for x in streets:
    pass  # keep ordinal rank from access2.py (matches rank_min/rank_max)
ch=[]
for fn,cat in [('phase1_registered_venues.csv','reg'),('phase1_map_only_venues.csv','map')]:
    for r in rd(fn):
        if '深汕' in r['district_zh']: continue
        dist=r['district_zh'].replace('深圳市','')
        rel=r.get('religion') or ('天主教' if '天主' in r['name_zh'] else '基督教')
        nm=r['name_zh'].replace('(位置以邻近地点推定)','')
        ch.append(dict(n=nm,e=church_en(r['name_zh'],rel,dist),r='cath' if rel=='天主教' else 'prot',cat=cat,d=dist,
          st=r.get('status_zh',''),addr=r.get('address_zh',''),lat=float(r['lat']) if r['lat'] else None,lng=float(r['lng']) if r['lng'] else None,
          src=r.get('source','Baidu Map POI (2026-11-26)') if cat=='reg' else 'Baidu Map POI '+r['baidu_uid']+' (2026-11-26)',
          conf=r.get('match',''),note=r.get('note','')))
sch=[[r['name_zh'],{'school':'s','university':'u','college':'c'}[r['kind']],float(r['lat']),float(r['lng'])] for r in rd('layer_schools_osm.csv')]
met=[[r['name_zh'],r['name_en'],float(r['lat']),float(r['lng'])] for r in rd('layer_metro_osm.csv')]
cr=rd('layer_crossings.csv'); hi=rd('layer_history.csv')
regpos={c['n']:(c['lat'],c['lng']) for c in ch}
for h in hi:
    if not h['lat']:
        k={'黄麻布堂':'基督教黄麻布堂','宝安堂（西乡布道所）':'基督教宝安堂'}.get(h['name_zh'])
        if k and regpos.get(k): h['lat'],h['lng']=regpos[k]
from opencc import OpenCC
_cc=OpenCC('t2s')
def simp(x):
    if isinstance(x,str): return _cc.convert(x).replace('鮜','鲘')
    if isinstance(x,dict): return {k:simp(v) for k,v in x.items()}
    if isinstance(x,list): return [simp(v) for v in x]
    return x
geo=simp(geo)
ml=[x for x in json.load(open(D+'layer_metro_lines_osm.json')) if x['e']!='Line 2/8']

# ---- Christian Weekly survey (基督教周报【游深圳访教会】2025-26): confirm, add, compare
import re as _re
from phase1 import bdmc2wgs
CWR=[r for r in rd('cw_churches_2026-11-26.csv')]
def core(n): return _re.sub(r'基督教会|基督教|基督','',_re.sub(r'^(深圳市|深圳)?(宝安区|坪山)?','',n)).replace('（万汇堂）','万汇堂').replace('聚会点','').replace('教会','').replace('堂','')
ALIAS={'福音':'三祝里','沙井':'沙井','公明':'公明','万汇':'万汇','坂田':'坂田','龙岗':'龙岗'}
cwmap={}
for r in CWR:
    k=core(r['name_zh']); cwmap.setdefault(k,r)
POI={r['query_target']:r for r in rd('baidu_poi_cw_2026-11-26.csv')}
for c in ch:
    if c['r']!='prot': continue
    k=core(c['n']); k=ALIAS.get(k,k)
    r=cwmap.get(k)
    if not r: continue
    c['cw']=r
    if c['cat']=='map': c['cat']='med'; c['src']=c['src']+'; confirmed in 基督教周报【游深圳访教会】 '+r['article_dates']
    if c['n']=='基督教福星堂' and not c['lat']:
        p=POI['基督教福星堂(福星花园大厦)']; c['lat'],c['lng']=[round(v,6) for v in bdmc2wgs(float(p['x']),float(p['y']))[::-1]]; c['conf']='building'; c['addr']='深圳市福田区福星路162号福星花园大厦四楼'; c['d']='福田区'
NEW={'深圳市基督教蒙恩教会':'蒙恩教会','光明基督教会':'光明基督教会(碧眼新村)','坪山基督教江岭教会':'坪山基督教江岭教会','基督教黄田聚会点':'基督教黄田聚会点','深圳市宝安区基督教福永聚会点':'深圳市宝安区基督教福永聚会点','基督教东美活动点':'基督教东美活动点','基督教园山教会':'基督教园山教会'}
for r in CWR:
    if r['name_zh'] not in NEW: continue
    key=NEW[r['name_zh']]; p=POI.get(key) or POI.get(r['name_zh']) or (POI['基督教福星堂(福星花园大厦)'] if '蒙恩' in key else None)
    lng,lat=bdmc2wgs(float(p['x']),float(p['y']))
    nm=r['name_zh'].replace('深圳市宝安区','').replace('深圳市','')
    ch.append(dict(n=nm,e=church_en(nm,'基督教',r['district_zh']),r='prot',cat='med',d=r['district_zh'] if '福星' not in r['address_or_location'] else '福田区',
       st={'registered church':'宗教活动场所','meeting point':'聚会点','activity point':'活动点'}.get(r['status'],r['status']),addr=r['address_or_location'],
       lat=round(lat,6),lng=round(lng,6),src='基督教周报【游深圳访教会】 '+r['article_dates']+'; position: Baidu Map '+p['baidu_name'],conf=p['level'],note='',cw=r))
for c in ch:
    if c['cat']=='map' and c['n'] in ('天主教深圳圣保禄堂','龙岗区天主教堂','龙华天主堂'): c['cat']='med'; c['src']+='; listed by weekdaymasses.org.uk / xinde.org / 深圳本地宝'
# --- web sources (agent sweep 26 Nov 2026) ---
WEB=rd('web_churches_2026-11-26.csv')
WEBMAP={'基督教深圳堂（梅林堂）':'基督教深圳堂','深圳市基督教南山堂':'基督教南山堂','深圳白石洲基督教堂':'基督教白石洲堂','深圳市基督教宝安堂':'基督教宝安堂','基督教龙岗堂（旧址）':'基督教龙岗堂','基督教布吉堂':'基督教布吉堂','深圳市宝安区基督教福永聚会点':'基督教福永聚会点','基督教浪口堂':'基督教浪口堂','松岗朝鲜堂（松岗堂朝鲜族聚会）':'基督教松岗堂','天主教深圳圣安多尼堂':'天主教深圳圣安多尼堂','南头天主堂（圣保禄堂／南头圣婴堂）':'天主教深圳圣保禄堂','天主教小德兰国际教堂（圣小德兰堂）':'天主教小德兰国际教堂','宝安耶稣君王堂':'天主教宝安堂','龙岗天主堂（耶稣显容堂）':'龙岗区天主教堂','坂田圣若瑟堂':'天主教坂田堂','龙华圣母无染原罪堂':'龙华天主堂','光明天主堂（圣方济各·沙勿略堂）':('天主堂','光明区'),'坪山天主堂（三大天使堂）':('天主堂','坪山区'),'盐田天主之母堂':'盐田区天主教活动处所','天主教圣家堂':'天主教圣家堂'}
WNEW={'深圳市基督教新恩堂（原新园堂）':('深圳市基督教新恩堂','prot',1269532122,256306852,'building','Baidu Map 通业大厦-南塔','宗教活动场所'),
      '黄麻布耶稣圣心堂（黄麻布天主堂）':('黄麻布耶稣圣心堂','cath',1267645926,257604304,'building','Baidu Map 天主堂 (黄麻布路190号)','天主堂'),
      '水田圣亚纳堂（水田天主堂）':('水田圣亚纳堂','cath',1268684105,257806527,'village (low)','Baidu Map 水田村, village-level','弥撒点'),
      '深圳土洋玫瑰堂':('土洋玫瑰堂','cath',1273660477,256946011,'village (low)','Baidu Map 土洋村, village-level','天主堂')}
def _find(t):
    for c in ch:
        if (isinstance(t,tuple) and c['n']==t[0] and c['d']==t[1]) or c['n']==t: return c
for r in WEB:
    note=r['notes'].split('. ',1)[1] if '. ' in r['notes'] else r['notes']
    wd=dict(lang=r['languages'],intl=r['international_service'],note=note[:400],src=r['source_dates'])
    if r['name_zh'] in WEBMAP:
        c=_find(WEBMAP[r['name_zh']])
        if c is None: print('WEB no match',r['name_zh']); continue
        c.setdefault('web',[]).append(wd)
        if c['cat']=='map': c['cat']='med'; c['src']+='; listed in web directories (see profile)'
    elif r['name_zh'] in WNEW:
        nm,tr,x,y,conf,pos,st=WNEW[r['name_zh']]; lng,lat=bdmc2wgs(x,y)
        ch.append(dict(n=nm,e=re.sub(r'\s*\(.*?\)','',r['name_en']),r=tr,cat='med',d=r['district_zh'],st=st,addr=r['address'],
            lat=round(lat,6),lng=round(lng,6),src=r['sources'].split(';')[0].strip()+' ('+r['source_dates']+'); position: '+pos,conf=conf,note='',web=[wd]))
# --- timeline years and seats (26 Nov) ---
CATYR={('天主教深圳圣保禄堂',''):(1992,'Nantou parish opened Dec 1992 (xinde 2015)'),('黄麻布耶稣圣心堂',''):(1991,'reopened 25 Dec 1991 (xinde 2015)'),
 ('天主教宝安堂',''):(1997,'parish in rented premises 1997; church 2010 (xinde 2015)'),('龙岗区天主教堂',''):(1997,'parish in rented premises 1997 (xinde 2015)'),
 ('天主教深圳圣安多尼堂',''):(2001,'church completed 2001 (xinde 2015)'),('天主堂','光明区'):(2006,'Gongming parish 2006 (xinde 2015)'),
 ('盐田区天主教活动处所',''):(2008,'Wutong Road parish 2008 (xinde 2015)'),('天主教圣家堂',''):(2011,'Luohu Dongle parish 2011 (xinde 2015)'),
 ('天主堂','坪山区'):(2011,'Tangkeng parish 2011 (xinde 2015)'),('龙华天主堂',''):(2011,'Qinghu parish 2011, probably its predecessor (xinde 2015)'),
 ('深圳市基督教新恩堂',''):(2014,'opened 2014-05-11 (sztq.org directory)'),
 ('基督教香蜜湖堂',''):(1997,'meeting point 1997; church 2010 (church page)'),('基督教浪口堂',''):(1984,'reopened 1984 (gdpcc.org)'),('基督教黄麻布堂',''):(1988,'reopened 1988 (gdpcc.org)')}
import os as _os
YS={}
if _os.path.exists(D+'cw_years_seats_2026-11-26.csv'):
    for r in rd('cw_years_seats_2026-11-26.csv'): YS[r['name_zh']]=r
def _int(x):
    m=re.search(r'\d[\d,]*',x or ''); return int(m.group(0).replace(',','')) if m else None
CWBY={r['article_dates']:r['name_zh'] for r in CWR}
for c in ch:
    k=(c['n'],c['d'] if c['n']=='天主堂' else '')
    if k in CATYR: c['yr'],c['yb']=CATYR[k]
    cw=c.get('cw')
    y=YS.get(cw['name_zh']) if cw else None
    if y:
        if _int(y['year_for_timeline']): c['yr'],c['yb']=_int(y['year_for_timeline']),y['timeline_basis'][:120]
        if _int(y['seats_main']): c['sm']=_int(y['seats_main'])
        if _int(y['seats_other']): c['so']=_int(y['seats_other'])
        if _int(y['attendance']): c['att']=_int(y['attendance'])
        if c.get('sm') or c.get('att'): c['capsrc']='基督教周报【游深圳访教会】 '+y['article_ids'][:60]
    if not c.get('yr') and cw:
        for f in ('reopened_or_registered_year','founded_year'):
            v=_int(cw.get(f))
            if v and v>=1979: c['yr'],c['yb']=v,f.replace('_',' '); break
    if not c.get('sm') and cw and _int(cw.get('seats')): c['sm']=_int(cw['seats']); c['capsrc']='基督教周报【游深圳访教会】'
WY={}
if _os.path.exists(D+'web_years_seats_2026-11-26.csv'):
    for r in rd('web_years_seats_2026-11-26.csv'): WY.setdefault(r['name_zh'],[]).append(r)
WAL={'宝安耶稣君王堂（天主教）':'天主教宝安堂','天主教圣安多尼堂':'天主教深圳圣安多尼堂','南头天主堂（圣保禄堂）':'天主教深圳圣保禄堂','基督教新恩堂':'深圳市基督教新恩堂'}
def _wfind(c):
    for k,v in WAL.items():
        if v==c['n'] and k in WY: return WY[k]
    for k,rs in WY.items():
        kk=re.sub(r'[（(].*?[)）]','',k)
        if (kk==c['n'] or kk.replace('深圳市','')==c['n'] or core(kk)==core(c['n'])) and all(r['district_zh'][:2] in (c['d'],c['d'][:2]) or not r['district_zh'] for r in rs[:1]): return rs
for c in ch:
    rs=_wfind(c) or []
    for r in rs:
        y=_int(r['year_for_timeline'])
        if y and y>=1979 and not c.get('yr'): c['yr'],c['yb']=y,(r['year_basis'] or '')[:100]+' ('+(r['source_date'] or 'web')+')'
        sm=_int(r['seats_main'])
        if sm and not c.get('sm'):
            c['sm']=sm; c['so']=_int(r['seats_other']) or c.get('so'); c['capsrc']=(r['source_url'] or '')[:80]+' '+(r['source_date'] or '')
        at=_int(r['attendance'])
        if at and not c.get('att') and c['n'] not in ('基督教侨城堂','基督教坑梓堂','基督教西乡堂'): c['att']=at
for c in ch:
    r=c.pop('cw',None)
    if r: c['cwd']=dict(fy=r['founded_year'],mo=r['mission_origin'],ry=r['reopened_or_registered_year'],by=r['current_building_year'],bt=r['building_type'],
        seats=r['seats'],att=r['attendance'],ab=r['attendance_basis'],sv=r['sunday_services'],oth=r['other_congregations_or_sites'],lang=r['languages'],
        prof=r['congregation_profile'],min=r['ministries'],rel=r['relocations'],metro=r['nearest_metro'],note=r['notes'],arts=r['article_dates'])
print('cw matched',sum(1 for c in ch if 'cwd' in c),'cats',{k:sum(1 for c in ch if c['cat']==k) for k in ('reg','med','map')})
import csv as _csv
_w=_csv.writer(open(D+'churches_all.csv','w',newline='',encoding='utf-8-sig'));_w.writerow(['name_zh','category','tradition','district_zh','lat','lng'])
for c in ch:
    if c['lat']: _w.writerow([c['n'],c['cat'],c['r'],c['d'],c['lat'],c['lng']])
sens=rd('sensitivity_v2.csv')
WHO={r['name_zh']:r for r in rd('church_who_served_2026-11-26.csv')}
for c in ch:
    w=WHO.get(c['n'])
    if w: c['who']=dict(le=w['languages_en'],lz=w['languages_zh'],intl=w['international'],cg=w['congregation_notes'],fd=w['founded'],s=w['sources'],ms=w.get('migrant_share',''),mn=w.get('migrant_note',''))
histpop=[[1982,351900],[1990,1667400],[2000,7008400],[2010,10357900],[2020,17494398],[2024,17989500]]
data=dict(rail=json.load(open(D+'layer_rail_osm_2026-11-26.json')),sens=sens,histpop=histpop,lines=ml,streets=streets,churches=ch,schools=sch,metro=met,crossings=cr,history=[h for h in hi],built='2026-11-26')
data=simp(data)
json.dump(data,open(S+'data.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(geo,open(S+'geo.json','w'),ensure_ascii=False,separators=(',',':'))
import os; print({f:os.path.getsize(S+f) for f in ['data.json','geo.json']})
for c in ch[:6]+ch[-6:]: print(c['n'],'|',c['e'])
print([s['e'] for s in streets[:14]])
