# static downloads for /luxembourg/data/
import json,csv,io
R='/home/user/root/luxembourg/'
D=json.load(open('/tmp/lx/out/D.json'))
PLN={'building':'church building','address':'worship address','area':'locality centre (no street address)','none':'not placed'}
h=['id','name','family','church_list','network','tradition','address','postcode','canton','commune_or_quartier','area_code','languages','placed','evidence','website','openstreetmap','latitude','longitude']
o=io.StringIO();w=csv.writer(o,lineterminator='\n');w.writerow(h);feats=[]
for c in sorted(D['cong'],key=lambda c:c['n'].lower()):
    row=[c['id'],c['n'],c['fm'],c['dn'],c['net'],c['t'],c['a'] if c['p']!='area' else '',c['z'],c['b'],c['nt'],c['ni'],'; '.join(c['lt'] or []),PLN.get(c['p'],c['p']),'church list, directory or Wikidata' if c['ti']=='d' else 'OpenStreetMap only',c['w'],c['osm'],c['la'],c['lo']]
    w.writerow(row);feats.append({'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':dict(zip(h[:-2],row[:-2]))})
open(R+'data/luxembourg_churches.csv','w').write(o.getvalue())
json.dump({'type':'FeatureCollection','features':feats},open(R+'data/luxembourg_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
ks=['pop','chg','u15','o65','etr','pov','arr','sa','inc','ch','ppc','beyond','gap']
nm={'pop':'residents_2026','chg':'growth_2016_26_pct_per_year','u15':'aged_under_15_pct','o65':'aged_65_plus_pct','etr':'foreign_nationals_pct','pov':'non_eu_nationals_pct','arr':'born_abroad_pct','sa':'unemployment_rate_pct','inc':'median_monthly_salary_eur','ch':'churches_per_10k','ppc':'residents_per_church_15min_walk','beyond':'beyond_15min_walk_pct','gap':'gap_index'}
o=io.StringIO();w=csv.writer(o,lineterminator='\n');w.writerow(['code','name','type','commune','canton','ranked']+[nm[k] for k in ks])
for f in D['nta']['features']:
    p=f['properties'];w.writerow([p['id'],p['n'],'quartier' if p['q'] else 'commune',p['cm'],p['b'],'yes' if p['m']['gap'][0] is not None else 'no']+[('' if p['m'].get(k,[None])[0] is None else p['m'][k][0]) for k in ks])
open(R+'data/luxembourg_areas.csv','w').write(o.getvalue())
print('ok')
