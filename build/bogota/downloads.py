import json,csv,os
D=json.load(open('/tmp/mx/work/D.json'));O='/home/user/freddylaw17.github.io/mexico-city/data/';os.makedirs(O,exist_ok=True)
FAM={f[0]:f[1] for f in D['fam']}
PL={'building':'church building (OpenStreetMap)','address':'DENUE location','area':'neighbourhood centre (flat address withheld)'}
DSN={'r':'registered religious association name','n':'church name','t':'territory (Catholic diocese)','w':'church website','o':'OpenStreetMap tag','':''}
H=['id','name','family','denomination_or_network','denomination_source','registered_association','tradition','address','postcode','alcaldia','neighbourhood','ageb','languages','placed','evidence','first_listed','website','latitude','longitude']
rows=[]
for c in sorted(D['cong'],key=lambda c:c['n']):
    rows.append([c['id'],c['n'],FAM[c['g']],c['dn'],DSN.get(c['ds'],c['ds']),c['rs'],c['t'],c['a'],c['z'],c['b'],c['nt'],c['ni'],'; '.join(c['lt']),PL.get(c['p'],c['p']),'INEGI DENUE' if c['ti']=='d' else 'OpenStreetMap only',c['y'],c['w'],c['la'],c['lo']])
with open(O+'mexico_city_churches.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(H);w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r[-1],r[-2]]},'properties':dict(zip(H[:-2],r[:-2]))} for r in rows if r[-2] is not None]
json.dump({'type':'FeatureCollection','features':fs},open(O+'mexico_city_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
K=['pop','chg','u15','o65','cath','evan','norel','nonc','mig','ind','esc','nohs','noint','ch','ppc','beyond','gap']
NAMES={'pop':'residents_2020','chg':'residents_change_2010_2020_pct','u15':'aged_under_15_pct','o65':'aged_65_plus_pct','cath':'catholic_pct','evan':'protestant_evangelical_biblical_pct','norel':'no_religion_pct','nonc':'no_religion_or_other_religion_pct','mig':'born_in_another_state_or_country_pct','ind':'in_indigenous_households_pct','esc':'mean_years_of_schooling','nohs':'no_health_service_affiliation_pct','noint':'homes_without_internet_pct','ch':'churches_per_10000','ppc':'residents_per_church_15min_walk','beyond':'no_church_15min_walk_pct','gap':'gap_index'}
cnt={}
for c in D['cong']: cnt[c['ni']]=cnt.get(c['ni'],0)+1
with open(O+'mexico_city_neighbourhoods.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['ageb','neighbourhood','alcaldia','residential','rural']+[NAMES[k] for k in K]+['filled_with_alcaldia_average','gap_rank','gap_rank_p5','gap_rank_p95','gap_part_no_religion','gap_part_schooling','gap_part_residents_per_church','gap_part_growth','gap_robust_top_fifth','churches_on_map'])
    for ft in D['nta']['features']:
        n=ft['properties'];m=n.get('m',{})
        def v(k):
            a=m.get(k)
            if not a or a[0] is None: return ''
            return round(a[0]) if k=='pop' else round(a[0],2)
        fill=[NAMES[k] for k in K if m.get(k) and len(m[k])>3 and m[k][3]=='c']
        gr=n.get('gr')
        w.writerow([n['id'],n['n'],n['b'],int(bool(n.get('res'))),n.get('ru',0)]+[v(k) for k in K]+['; '.join(fill),*(gr[:3] if gr else ['','','']),*(gr[3] if gr else ['','','','']),int(n.get('cc')=='l'),cnt.get(n['id'],0)])
print(len(rows),len(fs))
