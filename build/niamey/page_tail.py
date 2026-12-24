pre,post=t[:t.index('<style')],t[t.index('<style'):]
for p,r_ in [(r'\bzones\b','areas'),(r'\bZones\b','Areas'),(r'\bzone\b','area'),(r'\bZone\b','Area'),(r'\bmunicipalities\b','arrondissements'),(r'\bMunicipalities\b','Arrondissements'),(r'\bmunicipality\b','arrondissement'),(r'\bMunicipality\b','Arrondissement'),(r'\ba area\b','an area'),(r'\bA area\b','An area')]:
    post=re.sub(p,r_,post)
t=pre+post
a=t.index('function findings(){');b=t.index("/* ---------- views, panels, controls */",a)
t=t[:a]+open('/tmp/nia/build/fa.js').read().strip()+'\n\n'+t[b:]
i=t.index('\nconst D=')+len('\nconst D=');j=t.index(';\n',i)
t=t[:i]+json.dumps(D,separators=(',',':'),ensure_ascii=False)+t[j:]
t=t.replace('data-map="Doha"','data-map="Niamey"')
for w_ in ['Doha','Qatar','Religious Complex','Mesaimeer','2020 census','Dubai','Metro']:
    for m in re.finditer(w_,t):
        k=m.start();ctx=t[max(0,k-90):k+50]
        if 'href="/doha/"' in ctx or 'Dubai and Doha' in ctx: continue
        print('LEFT',w_,repr(ctx))
os.makedirs(R+'niamey/data',exist_ok=True)
open(R+'niamey/index.html','w').write(t)
PL={'building':'church building (OpenStreetMap or GCatholic map)','area':'approximate: middle of its quartier'}
with open(R+'niamey/data/niamey_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','name_fr','family','tradition','arrondissement','area','placed','website','sources','latitude','longitude'])
    for c in D['cong']: w.writerow([c['id'],c['n'],c['fr'],c['fm'],c['t'],c['b'],c['nt'],PL[c['p']],c['w'],' '.join(c['src']),c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'name_fr':c['fr'],'family':c['fm'],'tradition':c['t'],'area':c['nt'],'arrondissement':c['b'],'placed':PL[c['p']],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'niamey/data/niamey_churches.geojson','w'),ensure_ascii=False)
with open(R+'niamey/data/niamey_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['area_code','area','outline','arrondissement','area_km2','residents_2020_est','residents_2025_est','residents_per_km2','growth_2020_2025_pct','relative_wealth_index','road_km_nearest_church','straight_km_nearest_church','pct_residents_over_3km_road','nearest_church','distance_gap','gap_rank','gap_rank_best','gap_rank_worst'])
    for x in D['nta']['features']:
        p=x['properties'];m=p['m'];g=p['gr'] or [None,None,None]
        w.writerow([p['code'],p['n'],'OpenStreetMap quartier' if p['kind']=='osm' else 'approximate (around an OpenStreetMap place point)',p['b'],p['km2'],p['p20'],p['p25'],m['dens'][0],m['chg15'][0],m['men'][0],m['road'][0],m['line'][0],m['chg20'][0],p['site'],m['gap'][0],g[0],g[1],g[2]])
print('page bytes',len(t),N,NZ,NM,TOT)
