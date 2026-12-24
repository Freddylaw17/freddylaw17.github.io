import json,csv,os
D=json.load(open('/tmp/bo/work/D.json'));O='/home/user/site/bogota/data/';os.makedirs(O,exist_ok=True)
FAM={f[0]:f[1] for f in D['fam']}
PL={'building':'church building (OpenStreetMap)','address':'listed address (Archdiocese directory or District register)','point':'city data point (IDECA place names)','listing':'online listing point (Overture Maps)','area':'neighbourhood centre (flat or office address withheld)'}
TI={'a':'Archdiocese of Bogotá directory','g':'District register or city place names','s':'OpenStreetMap only','v':'online listing only (Overture Maps)'}
SRN={'A':'Archdiocese directory','R':'District register','O':'OpenStreetMap','I':'IDECA place names','V':'online listing'}
DSN={'a':'Archdiocese parish directory','r':'District register','n':'church name','t':'territory (Catholic diocese)','w':'church website','o':'OpenStreetMap tag','':''}
H=['id','name','family','denomination_or_network','denomination_source','tradition','address','localidad','neighbourhood','sector_code','languages','placed','evidence','all_sources','website','latitude','longitude']
rows=[]
for c in sorted(D['cong'],key=lambda c:c['n']):
    rows.append([c['id'],c['n'],FAM[c['g']],c['dn'],DSN.get(c['ds'],c['ds']),c['t'],c['a'],c['b'],c['nt'],c['ni'],'; '.join(c['lt']),PL.get(c['p'],c['p']),TI[c['ti']],'; '.join(SRN[x] for x in c['sr']),c['w'],c['la'],c['lo']])
with open(O+'bogota_churches.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(H);w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r[-1],r[-2]]},'properties':dict(zip(H[:-2],r[:-2]))} for r in rows]
json.dump({'type':'FeatureCollection','features':fs},open(O+'bogota_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
K=['pop','dens','chg','u20','o60','s12','s56','lowed','univ','noint','ch','ppc','beyond','gap']
NAMES={'pop':'residents_2018','dens':'residents_per_hectare','chg':'built_floor_area_change_2018_2026_pct','u20':'aged_under_20_pct','o60':'aged_60_plus_pct','s12':'homes_strata_1_2_pct','s56':'homes_strata_5_6_pct','lowed':'primary_or_no_schooling_pct','univ':'higher_education_pct','noint':'homes_without_internet_pct','ch':'churches_per_10000','ppc':'residents_per_church_15min_walk','beyond':'no_church_15min_walk_pct','gap':'gap_index'}
cnt={}
for c in D['cong']: cnt[c['ni']]=cnt.get(c['ni'],0)+1
with open(O+'bogota_neighbourhoods.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['sector_code','neighbourhood','localidad','residential','rural']+[NAMES[k] for k in K]+['gap_rank','gap_rank_p5','gap_rank_p95','gap_part_strata_1_2','gap_part_residents_per_church','gap_part_growth','gap_robust_top_fifth','churches_on_map'])
    for ft in D['nta']['features']:
        n=ft['properties'];m=n.get('m',{})
        def v(k):
            a=m.get(k)
            if not a or a[0] is None: return ''
            return round(a[0]) if k=='pop' else round(a[0],2)
        gr=n.get('gr')
        w.writerow([n['id'],n['n'],n['b'],int(bool(n.get('res'))),n.get('ru',0)]+[v(k) for k in K]+[*(gr[:3] if gr else ['','','']),*(gr[3] if gr else ['','','']),int(n.get('cc')=='l'),cnt.get(n['id'],0)])
print(len(rows),len(fs))
