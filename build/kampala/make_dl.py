import json,csv,os
D=json.load(open('/tmp/kp/out/D.json'));O='/home/user/freddylaw17.github.io/kampala/data/';os.makedirs(O,exist_ok=True)
PL={'building':'church building (OpenStreetMap)','address':'online map listing (Overture Maps)','area':'parish centre (address withheld)','none':'not placed'}
EV={'d':'church building on OpenStreetMap','s':'online listing only'}
cols=['id','name','family','family_evidence','sources','tradition','division','parish','parish_code','languages','placed','evidence','website','openstreetmap','latitude','longitude']
rows=[]
for c in D['cong']:
    rows.append(dict(id=c['id'],name=c['n'],family=c['fm'],family_evidence=c['lb'],sources=c['dn'],tradition=c['t'],division=c['b'],parish=c['nt'],parish_code=c['ni'] or '',languages='; '.join(c.get('lt') or []),placed=PL[c['p']],evidence=EV[c['ti']],website=c['w'],openstreetmap=c.get('osm',''),latitude=c['la'] if c['la'] is not None else '',longitude=c['lo'] if c['lo'] is not None else ''))
with open(O+'kampala_churches.csv','w',newline='') as f:
    w=csv.DictWriter(f,cols);w.writeheader();w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r['longitude'],r['latitude']]},'properties':{k:r[k] for k in cols if k not in('latitude','longitude')}} for r in rows if r['latitude']!='']
json.dump({'type':'FeatureCollection','features':fs},open(O+'kampala_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
nc=['parish_code','parish','division','residents_2024_estimate','residents_per_km2','households_without_improved_sanitation_pct','neet_18_30_pct','under_18_pct','churches_per_10000','residents_per_church_15min_walk','no_church_15min_walk_pct','gap_index','gap_rank','gap_rank_low','gap_rank_high','part_need','part_residents_per_church','part_young_adults_neet','robust_top_fifth','census_2024_parishes']
K=['pop','etr','sa','neet','u18','ch','ppc','beyond','gap']
with open(O+'kampala_parishes.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(nc)
    for ft in sorted(D['nta']['features'],key=lambda x:(x['properties']['b'],x['properties']['n'])):
        p=ft['properties'];m=p['m'];gr=p.get('gr') or ['','','',['','','']]
        w.writerow([p['id'],p['n'],p['b']]+[('' if m[k][0] is None else m[k][0]) for k in K]+[gr[0],gr[1],gr[2]]+list(gr[3])+['yes' if p.get('cc')=='l' else '','; '.join(p.get('cen') or [])])
open('/home/user/freddylaw17.github.io/kampala/d.js','w').write('const D='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(rows),len(fs))
