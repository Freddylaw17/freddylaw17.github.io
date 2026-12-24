import json,csv,os
D=json.load(open('/tmp/li/work/D_final.json'));O='/home/user/site/lima/data/';os.makedirs(O,exist_ok=True)
FAM={f[0]:f[1] for f in D['fam']}
PL={'building':'church building (OpenStreetMap)','address':'parish list point (Archdiocese of Lima finder or GCatholic) or street address','listing':'online listing point (Overture Maps)'}
TI={'a':'Catholic parish list (Archdiocese of Lima, Diocese of Lurín, GCatholic)','s':'OpenStreetMap only','v':'online listing only (Overture Maps)'}
SRN={'A':'Archdiocese of Lima parish finder','L':'Diocese of Lurín parish list','G':'GCatholic','O':'OpenStreetMap','V':'online listing'}
DSN={'a':'Catholic parish list','n':'church name','t':'territory (Catholic diocese)','w':'church website','o':'OpenStreetMap tag','':''}
H=['id','name','family','denomination_or_network','denomination_source','tradition','address','district','area','hex_code','languages','placed','evidence','all_sources','website','latitude','longitude']
rows=[]
for c in sorted(D['cong'],key=lambda c:c['n']):
    rows.append([c['id'],c['n'],FAM[c['g']],c['dn'],DSN.get(c['ds'],c['ds']),c['t'],c['a'],c['b'],c['nt'],c['ni'],'; '.join(c['lt']),PL.get(c['p'],c['p']),TI[c['ti']],'; '.join(SRN[x] for x in c['sr']),c['w'],c['la'],c['lo']])
with open(O+'lima_churches.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(H);w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r[-1],r[-2]]},'properties':dict(zip(H[:-2],r[:-2]))} for r in rows]
json.dump({'type':'FeatureCollection','features':fs},open(O+'lima_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
K=['pop','dens','chg','pov','u15','o65','quech','cath','evan','norel','ch','ppc','beyond','gap']
NAMES={'pop':'residents_2025_grid_share','dens':'residents_per_hectare','chg':'district_residents_change_2017_2025_pct','pov':'district_monetary_poverty_2018_pct','u15':'district_aged_under_15_pct_2017','o65':'district_aged_65_plus_pct_2017','quech':'district_quechua_aymara_pct_2017','cath':'district_catholic_pct_2017','evan':'district_evangelical_pct_2017','norel':'district_no_religion_pct_2017','ch':'churches_per_10000','ppc':'residents_per_church_15min_walk','beyond':'no_church_15min_walk_pct','gap':'gap_index'}
cnt={}
for c in D['cong']: cnt[c['ni']]=cnt.get(c['ni'],0)+1
with open(O+'lima_areas.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['hex_code','area','district','province','residential']+[NAMES[k] for k in K]+['gap_rank','gap_rank_p5','gap_rank_p95','gap_part_poverty','gap_part_residents_per_church','gap_part_growth','gap_robust_top_fifth','churches_on_map'])
    for ft in D['nta']['features']:
        n=ft['properties'];m=n.get('m',{})
        def v(k):
            a=m.get(k)
            if not a or a[0] is None: return ''
            return round(a[0]) if k=='pop' else round(a[0],2)
        gr=n.get('gr')
        w.writerow([n['id'],n['n'],n['b'],n.get('r',''),int(bool(n.get('res')))]+[v(k) for k in K]+[*(gr[:3] if gr else ['','','']),*(gr[3] if gr else ['','','']),int(n.get('cc')=='l'),cnt.get(n['id'],0)])
print(len(rows),len(fs))
