import json,csv,os
D=json.load(open('/tmp/acc/out/D.json'));O='/home/user/site/accra/data/';os.makedirs(O,exist_ok=True)
PL={'building':'church building (OpenStreetMap)','address':'online map listing (Overture Maps)','area':'parish centre (address withheld)','none':'not placed'}
EV={'d':'church building on OpenStreetMap','s':'online listing only'}
cols=['id','name','family','family_evidence','sources','tradition','district','area','area_code','languages','placed','evidence','website','openstreetmap','latitude','longitude']
rows=[]
for c in D['cong']:
    rows.append(dict(id=c['id'],name=c['n'],family=c['fm'],family_evidence=c['lb'],sources=c['dn'],tradition=c['t'],district=c['b'],area=c['nt'],area_code=c['ni'] or '',languages='; '.join(c.get('lt') or []),placed=PL[c['p']],evidence=EV[c['ti']],website=c['w'],openstreetmap=c.get('osm',''),latitude=c['la'] if c['la'] is not None else '',longitude=c['lo'] if c['lo'] is not None else ''))
with open(O+'accra_churches.csv','w',newline='') as f:
    w=csv.DictWriter(f,cols);w.writeheader();w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r['longitude'],r['latitude']]},'properties':{k:r[k] for k in cols if k not in('latitude','longitude')}} for r in rows if r['latitude']!='']
json.dump({'type':'FeatureCollection','features':fs},open(O+'accra_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
nc=['area_code','area','district','h3_cell','residents_2025_estimate','residents_per_km2','growth_2015_2025_pct','district_poverty_incidence_pct','district_not_christian_pct','district_pentecostal_charismatic_pct','district_under_15_pct','churches_per_10000','residents_per_church_15min_walk','no_church_15min_walk_pct','gap_index','gap_rank','gap_rank_low','gap_rank_high','part_need','part_not_christian','part_residents_per_church','robust_top_fifth','named_after_nearest_place','other_places_inside']
K=['pop','etr','chg','mpi','nc','pent','u15','ch','ppc','beyond','gap']
with open(O+'accra_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(nc)
    for ft in sorted(D['nta']['features'],key=lambda x:(x['properties']['b'],x['properties']['n'])):
        p=ft['properties'];m=p['m'];gr=p.get('gr') or ['','','',['','','']]
        w.writerow([p['id'],p['n'],p['b'],p.get('h3','')]+[('' if m[k][0] is None else m[k][0]) for k in K]+[gr[0],gr[1],gr[2]]+list(gr[3])+['yes' if p.get('cc')=='l' else '','yes' if p.get('near') else '',p.get('also','')])
open('/home/user/site/accra/d.js','w').write('const D='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(rows),len(fs))
