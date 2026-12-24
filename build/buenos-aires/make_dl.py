import json,csv,os
D=json.load(open('/tmp/ba/out/D.json'));R='/home/user/site/buenos-aires/';O=R+'data/';os.makedirs(O,exist_ok=True)
PL={'building':'church building (OpenStreetMap or GCatholic.org)','address':'online map listing (Overture Maps) or registered parish address','area':'census tract centre (address withheld)','none':'not placed'}
EV={'d':'in a Catholic parish list (GCatholic.org or national register)','s':'open maps only'}
cols=['id','name','family','sources','tradition','partido_or_comuna','census_tract','census_tract_code','languages','placed','evidence','website','openstreetmap','latitude','longitude']
rows=[]
for c in D['cong']:
    rows.append(dict(id=c['id'],name=c['n'],family=c['fm'],sources=c['dn'],tradition=c['t'],partido_or_comuna=c['b'],census_tract=c['nt'],census_tract_code=c['ni'],languages='; '.join(c.get('lt') or []),placed=PL[c['p']],evidence=EV[c['ti']],website=c['w'],openstreetmap=c.get('osm',''),latitude=c['la'] if c['la'] is not None else '',longitude=c['lo'] if c['lo'] is not None else ''))
with open(O+'buenos_aires_churches.csv','w',newline='') as f:
    w=csv.DictWriter(f,cols);w.writeheader();w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r['longitude'],r['latitude']]},'properties':{k:r[k] for k in cols if k not in('latitude','longitude')}} for r in rows if r['latitude']!='']
json.dump({'type':'FeatureCollection','features':fs},open(O+'buenos_aires_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
nc=['census_tract_code','census_tract','partido_or_comuna','residents_2022','pop_change_2010_2022_pct_partido_or_comuna','aged_under_15_pct','aged_65_plus_pct','aged_80_plus_pct','households_material_deprivation_pct_ipmh','households_convergent_deprivation_pct','churches_per_10000','residents_per_church_15min_walk','no_church_15min_walk_pct','gap_index','gap_rank','gap_rank_low','gap_rank_high','part_need','part_residents_per_church','part_growth','robust_top_fifth']
K=['pop','chg','u15','o65','etr','sa','pov','ch','ppc','beyond','gap']
with open(O+'buenos_aires_tracts.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(nc)
    for ft in sorted(D['nta']['features'],key=lambda x:x['properties']['id']):
        p=ft['properties'];m=p['m'];gr=p.get('gr') or ['','','',['','','']]
        w.writerow([p['id'],p['n'],p['b']]+[('' if m[k][0] is None else m[k][0]) for k in K]+[gr[0],gr[1],gr[2]]+list(gr[3])+['yes' if p.get('cc')=='l' else ''])
open(R+'d.js','w').write('const D='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(rows),len(fs))
