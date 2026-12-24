import json,csv,os
D=json.load(open('/tmp/pa/D.json'));O='/home/user/freddylaw17.github.io/paris/data/';os.makedirs(O,exist_ok=True)
FAM={f[0]:f[1] for f in D['fam']}
PL={'building':'church building (OpenStreetMap)','address':'Sirene register address','area':'neighbourhood centre (home address withheld)'}
H=['id','name','family','register','tradition','address','postcode','commune','neighbourhood','iris','languages','placed','evidence','website','latitude','longitude']
rows=[]
for c in sorted(D['cong'],key=lambda c:c['n']):
    rows.append([c['id'],c['n'],FAM[c['g']],c.get('dn') or '',c.get('t') or '',c.get('a') or '',c.get('z') or '',c.get('b') or '',c.get('nt') or '',c.get('ni') or '','; '.join(c.get('lt') or []),PL.get(c['p'],c['p']),'Sirene register' if c['ti']=='d' else 'OpenStreetMap only',c.get('w') or '',c.get('la'),c.get('lo')])
with open(O+'paris_churches.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(H);w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r[15],r[14]]},'properties':dict(zip(H[:14],r[:14]))} for r in rows if r[14] is not None]
json.dump({'type':'FeatureCollection','features':fs},open(O+'paris_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
K=['pop','chg','u15','o65','imm','etr','pov','med','hlm','own','ch','ppc','beyond','gap']
NAMES={'pop':'residents_2022','chg':'residents_change_2016_2022_pct','u15':'aged_under_15_pct','o65':'aged_65_plus_pct','imm':'immigrants_pct','etr':'foreign_nationals_pct','pov':'poverty_rate_pct','med':'median_income_eur','hlm':'social_housing_pct','own':'owner_occupied_pct','ch':'churches_per_10000','ppc':'residents_per_church_15min_walk','beyond':'no_church_15min_walk_pct','gap':'gap_index'}
with open(O+'paris_neighbourhoods.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['iris','neighbourhood','commune','residential']+[NAMES[k] for k in K]+['poverty_rate_is_commune_average','gap_rank','gap_rank_p5','gap_rank_p95','gap_part_poverty','gap_part_residents_per_church','gap_part_growth','gap_robust_top_fifth','churches_on_map'])
    cnt={}
    for c in D['cong']: cnt[c.get('ni')]=cnt.get(c.get('ni'),0)+1
    for ft in D['nta']['features']:
        n=ft['properties'];m=n.get('m',{})
        def v(k):
            a=m.get(k)
            if not a or a[0] is None: return ''
            return round(a[0]) if k=='pop' else round(a[0],2) if isinstance(a[0],float) else a[0]
        gr=n.get('gr')
        w.writerow([n['id'],n['n'],n['b'],int(bool(n.get('res')))]+[v(k) for k in K]+[int(bool(m.get('pov') and len(m['pov'])>3 and m['pov'][3]=='c')),*(gr[:3] if gr else ['','','']),*(gr[3] if gr else ['','','']),int(n.get('cc')=='l'),cnt.get(n['id'],0)])
print(len(rows),len(fs))
