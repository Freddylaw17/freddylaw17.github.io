import json,csv,os
D=json.load(open('/tmp/tp/out/D.json'));O='/home/user/site/taipei/data/';os.makedirs(O,exist_ok=True)
PL={'building':'church building (OpenStreetMap)','address':'listed address'}
EV={'d':'listed in a directory or register','s':'OpenStreetMap only'}
cols=['id','name','family','family_zh','denomination_or_network','denomination_or_network_zh','denomination_from','listed_by','tradition','address','city','district','district_zh','village','village_zh','village_code','languages','placed','evidence','website','openstreetmap','latitude','longitude']
rows=[]
for c in D['cong']:
    rows.append(dict(id=c['id'],name=c['n'],family=c['fm'],family_zh=c['ff'],denomination_or_network=c['fed'],denomination_or_network_zh=c['fedz'],denomination_from={'name':'church name','list':'Catholic list','website':'church website','':''}[c['ev']],listed_by=c['dn'],tradition=c['t'],address=c['a'],city=c['r'],district=c['b'],district_zh=c['bz'],village=c['nt'],village_zh=c['ntz'],village_code=c['ni'],languages='; '.join(c.get('lt') or []),placed=PL[c['p']],evidence=EV[c['ti']],website=c['w'],openstreetmap=c.get('osm',''),latitude=c['la'],longitude=c['lo']))
with open(O+'taipei_churches.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,cols);w.writeheader();w.writerows(rows)
fs=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r['longitude'],r['latitude']]},'properties':{k:r[k] for k in cols if k not in('latitude','longitude')}} for r in rows]
json.dump({'type':'FeatureCollection','features':fs},open(O+'taipei_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
nc=['village_code','village','village_zh','district','district_zh','city','residents','residents_change_per_year_pct_2020_2026','aged_under_15_pct','aged_65_plus_pct','people_per_household','median_income_per_tax_unit_ntd_2023','first_quartile_income_ntd_2023','churches_per_10000','residents_per_church_15min_walk','no_church_15min_walk_pct','gap_index','gap_rank','gap_rank_low','gap_rank_high','part_need','part_residents_per_church','part_growth','robust_top_fifth']
K=['pop','chg','u15','o65','hhs','med','q1','ch','ppc','beyond','gap']
with open(O+'taipei_villages.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(nc)
    for ft in sorted(D['nta']['features'],key=lambda x:x['properties']['id']):
        p=ft['properties'];m=p['m'];gr=p.get('gr') or ['','','',['','','']]
        w.writerow([p['id'],p['n'],p['nz'],p['b'],p['bz'],p['r']]+[('' if m[k][0] is None else m[k][0]) for k in K]+[gr[0],gr[1],gr[2]]+list(gr[3])+['yes' if p.get('cc')=='l' else ''])
open('/home/user/site/taipei/d.js','w').write('const D='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(rows),len(fs))
