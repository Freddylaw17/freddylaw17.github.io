import json,csv,os
D=json.load(open('/tmp/sc/work/D.json'));O='/home/user/site/santiago/data/';os.makedirs(O,exist_ok=True)
FAM={f[0]:f[1] for f in D['fam']}
PL={'building':'church building (OpenStreetMap)','point':'GCatholic map point','listing':'online listing point (Overture Maps)'}
TI={'a':'Catholic parish directory (Archdiocese of Santiago or GCatholic)','s':'OpenStreetMap only','v':'online listing only (Overture Maps)'}
SRN={'A':'Archdiocese of Santiago directory','G':'GCatholic','O':'OpenStreetMap','V':'online listing'}
DSN={'a':'Catholic parish directory','n':'church name','t':'territory (diocese of nearest listed parish)','w':'church website','o':'OpenStreetMap tag','':''}
H=['id','name','family','denomination_or_network','denomination_source','tradition','address','comuna','neighbourhood','census_zone_code','languages','placed','evidence','all_sources','website','latitude','longitude']
rows=[]
for c in sorted(D['cong'],key=lambda c:c['n']):
    rows.append([c['id'],c['n'],FAM[c['g']],c['dn'],DSN.get(c['ds'],c['ds']),c['t'],c['a'],c['b'],c['nt'],c['ni'],'; '.join(c['lt']),PL.get(c['p'],c['p']),TI[c['ti']],'; '.join(SRN[x] for x in c['sr']),c['w'],c['la'],c['lo']])
with open(O+'santiago_churches.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(H);w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r[-1],r[-2]]},'properties':dict(zip(H[:-2],r[:-2]))} for r in rows]
json.dump({'type':'FeatureCollection','features':fs},open(O+'santiago_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
K=['pop','dens','u18','o60','imm','norel','yrs','lowed','univ','crowd','noint','apt','ch','ppc','beyond','gap']
NAMES={'pop':'residents_2024','dens':'residents_per_hectare','u18':'aged_under_18_pct','o60':'aged_60_plus_pct','imm':'born_abroad_pct','norel':'aged_15_plus_no_religion_pct_estimate','yrs':'average_years_schooling_18_plus','lowed':'primary_or_no_schooling_pct','univ':'tertiary_education_pct','crowd':'overcrowded_homes_pct','noint':'homes_without_internet_pct','apt':'homes_flats_pct','ch':'churches_per_10000','ppc':'residents_per_church_15min_walk','beyond':'no_church_15min_walk_pct','gap':'gap_index'}
cnt={}
for c in D['cong']: cnt[c['ni']]=cnt.get(c['ni'],0)+1
with open(O+'santiago_neighbourhoods.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['census_zone_code','neighbourhood','comuna','census_district','residential']+[NAMES[k] for k in K]+['gap_rank','gap_rank_p5','gap_rank_p95','gap_part_schooling','gap_part_no_religion','gap_part_residents_per_church','gap_robust_top_fifth','churches_on_map'])
    for ft in D['nta']['features']:
        n=ft['properties'];m=n.get('m',{})
        def v(k):
            a=m.get(k)
            if not a or a[0] is None: return ''
            return round(a[0]) if k=='pop' else round(a[0],2)
        gr=n.get('gr')
        w.writerow([n['id'],n['n'],n['b'],n.get('ds',''),int(bool(n.get('res')))]+[v(k) for k in K]+[*(gr[:3] if gr else ['','','']),*(gr[3] if gr else ['','','']),int(n.get('cc')=='l'),cnt.get(n['id'],0)])
print(len(rows),len(fs))
