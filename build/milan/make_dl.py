import json,csv
D=json.load(open('/tmp/mil/out/D.json'));O='/home/user/site/milan/data/'
PL={'building':'church building (OpenStreetMap)','address':'address in its source','area':'neighbourhood centre','none':'not placed'}
EV={'d':'listed by a church body or the City register','s':'OpenStreetMap only'}
cols=['id','name','family','type','listed_by','network','tradition','address','municipio','neighbourhood','nil_code','languages','placed','evidence','website','openstreetmap','latitude','longitude']
rows=[]
for c in D['cong']:
    rows.append(dict(id=c['id'],name=c['n'],family=c['fm'],type=c.get('k',''),listed_by=c['dn'],network=c.get('fed',''),tradition=c['t'],address=c['a'],municipio=c['b'],neighbourhood=c['nt'],nil_code=c['ni'],languages='; '.join(c.get('lt') or []),placed=PL[c['p']],evidence=EV[c['ti']],website=c['w'],openstreetmap=c.get('osm',''),latitude=c['la'] if c['la'] is not None else '',longitude=c['lo'] if c['lo'] is not None else ''))
with open(O+'milan_churches.csv','w',newline='') as f:
    w=csv.DictWriter(f,cols);w.writeheader();w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r['longitude'],r['latitude']]},'properties':{k:r[k] for k in cols if k not in('latitude','longitude')}} for r in rows if r['latitude']!='']
json.dump({'type':'FeatureCollection','features':fs},open(O+'milan_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
nc=['nil_code','neighbourhood','municipio','residents_2025','residents_change_per_year_pct_2020_2025','aged_under_15_pct','aged_65_plus_pct','foreign_citizenship_pct','taxpayers_under_10000_eur_pct','one_person_households_pct','average_income_per_taxpayer_eur','churches_per_10000','residents_per_church_15min_walk','no_church_15min_walk_pct','gap_index','gap_rank','gap_rank_low','gap_rank_high','part_need','part_residents_per_church','part_growth','robust_top_fifth']
K=['pop','chg','u15','o65','etr','sa','pov','med','ch','ppc','beyond','gap']
with open(O+'milan_neighbourhoods.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(nc)
    for ft in sorted(D['nta']['features'],key=lambda x:x['properties']['id'].zfill(4)):
        p=ft['properties'];m=p['m'];gr=p.get('gr') or ['','','',['','','']]
        w.writerow([p['id'],p['n'],p['b']]+[('' if m.get(k,[None])[0] is None else m[k][0]) for k in K]+[gr[0],gr[1],gr[2]]+list(gr[3])+['yes' if p.get('cc')=='l' else ''])
print(len(rows),len(fs))
