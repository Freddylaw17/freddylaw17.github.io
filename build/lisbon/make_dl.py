import json,csv,os
D=json.load(open('/tmp/lx/out/D.json'));O='/home/user/freddylaw17.github.io/lisbon/data/';os.makedirs(O,exist_ok=True)
PL={'building':'church building (OpenStreetMap or GCatholic.org)','address':'online map listing (Overture Maps)','area':'parish centre (address withheld)','none':'not placed'}
EV={'d':'in the Catholic parish list (GCatholic.org)','s':'open maps only'}
cols=['id','name','family','sources','parish_and_diocese','tradition','municipality','parish','parish_code','languages','placed','evidence','website','openstreetmap','latitude','longitude']
rows=[]
for c in D['cong']:
    rows.append(dict(id=c['id'],name=c['n'],family=c['fm'],sources=c['dn'],parish_and_diocese=c.get('fed',''),tradition=c['t'],municipality=c['b'],parish=c['nt'],parish_code=c['ni'],languages='; '.join(c.get('lt') or []),placed=PL[c['p']],evidence=EV[c['ti']],website=c['w'],openstreetmap=c.get('osm',''),latitude=c['la'] if c['la'] is not None else '',longitude=c['lo'] if c['lo'] is not None else ''))
with open(O+'lisbon_churches.csv','w',newline='') as f:
    w=csv.DictWriter(f,cols);w.writeheader();w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r['longitude'],r['latitude']]},'properties':{k:r[k] for k in cols if k not in('latitude','longitude')}} for r in rows if r['latitude']!='']
json.dump({'type':'FeatureCollection','features':fs},open(O+'lisbon_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
nc=['parish_code','parish','municipality','residents_2021','buildings_built_2011_2021_pct','aged_under_15_pct','aged_65_plus_pct','homes_rented_pct','no_secondary_education_15plus_pct','buildings_needing_repair_pct','higher_education_15plus_pct','churches_per_10000','residents_per_church_15min_walk','no_church_15min_walk_pct','gap_index','gap_rank','gap_rank_low','gap_rank_high','part_need','part_residents_per_church','part_new_building','robust_top_fifth']
K=['pop','chg','u15','o65','etr','sa','pov','med','ch','ppc','beyond','gap']
with open(O+'lisbon_parishes.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(nc)
    for ft in sorted(D['nta']['features'],key=lambda x:x['properties']['id']):
        p=ft['properties'];m=p['m'];gr=p.get('gr') or ['','','',['','','']]
        w.writerow([p['id'],p['n'],p['b']]+[('' if m[k][0] is None else m[k][0]) for k in K]+[gr[0],gr[1],gr[2]]+list(gr[3])+['yes' if p.get('cc')=='l' else ''])
open('/home/user/freddylaw17.github.io/lisbon/d.js','w').write('const D='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(rows),len(fs))
