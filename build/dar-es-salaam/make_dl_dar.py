import json,csv,os
D=json.load(open('/tmp/dar/out/D.json'));O='/home/user/site/dar-es-salaam/data/';os.makedirs(O,exist_ok=True)
PL={'building':'church building (OpenStreetMap or GCatholic.org)','address':'online map listing (Overture Maps)','area':'ward centre (address withheld)','none':'not placed'}
EV={'d':'in the Archdiocese of Dar es Salaam list (GCatholic.org)','s':'open maps only'}
cols=['id','name','family','family_evidence','sources','diocese','tradition','district','ward','ward_code','languages','placed','evidence','website','openstreetmap','latitude','longitude']
rows=[]
for c in D['cong']:
    rows.append(dict(id=c['id'],name=c['n'],family=c['fm'],family_evidence=c['lb'],sources=c['dn'],diocese=c.get('fed',''),tradition=c['t'],district=c['b'],ward=c['nt'],ward_code=c['ni'],languages='; '.join(c.get('lt') or []),placed=PL[c['p']],evidence=EV[c['ti']],website=c['w'],openstreetmap=c.get('osm',''),latitude=c['la'] if c['la'] is not None else '',longitude=c['lo'] if c['lo'] is not None else ''))
with open(O+'dar_es_salaam_churches.csv','w',newline='') as f:
    w=csv.DictWriter(f,cols);w.writeheader();w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r['longitude'],r['latitude']]},'properties':{k:r[k] for k in cols if k not in('latitude','longitude')}} for r in rows if r['latitude']!='']
json.dump({'type':'FeatureCollection','features':fs},open(O+'dar_es_salaam_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
nc=['ward_code','ward','district','residents_2022_census','population_growth_2012_2022_pct','residents_per_km2','relative_wealth_index','churches_per_10000','residents_per_church_15min_walk','no_church_15min_walk_pct','gap_index','gap_rank','gap_rank_low','gap_rank_high','part_need','part_residents_per_church','part_growth','robust_top_fifth']
K=['pop','chg','etr','sa','ch','ppc','beyond','gap']
with open(O+'dar_es_salaam_wards.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(nc)
    for ft in sorted(D['nta']['features'],key=lambda x:(x['properties']['b'],x['properties']['n'])):
        p=ft['properties'];m=p['m'];gr=p.get('gr') or ['','','',['','','']]
        w.writerow([p['id'],p['n'],p['b']]+[('' if m[k][0] is None else m[k][0]) for k in K]+[gr[0],gr[1],gr[2]]+list(gr[3])+['yes' if p.get('cc')=='l' else ''])
open('/home/user/site/dar-es-salaam/d.js','w').write('const D='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(rows),len(fs))
