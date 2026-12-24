# add network column to in-page CSV, write static downloads
import json,csv,io,re
R='/home/user/freddylaw17.github.io/brussels/'
for f in ['index.html','fr/index.html','nl/index.html']:
    s=open(R+f).read()
    a="'church_list','tradition'";b="'church_list','network','tradition'"
    if b not in s:
        assert s.count(a)==1;s=s.replace(a,b)
        a2="c.fm,c.dn,c.t,";assert s.count(a2)==1;s=s.replace(a2,"c.fm,c.dn,c.net,c.t,")
    open(R+f,'w').write(s)
D=json.load(open('/tmp/bx/out/D.json'))
PLN={'building':'church building','address':'church list address','area':'neighbourhood centre (no public address)','none':'not placed'}
h=['id','name','family','church_list','network','tradition','address','postcode','commune','neighbourhood','neighbourhood_code','languages','placed','evidence','website','openstreetmap','latitude','longitude']
o=io.StringIO();w=csv.writer(o,lineterminator='\n');w.writerow(h);feats=[]
for c in sorted(D['cong'],key=lambda c:c['n'].lower()):
    row=[c['id'],c['n'],c['fm'],c['dn'],c['net'],c['t'],c['a'] if c['p']!='area' else '',c['z'],c['b'],c['nt'],c['ni'],'; '.join(c['lt'] or []),PLN.get(c['p'],c['p']),'church list' if c['ti']=='d' else 'OpenStreetMap only',c['w'],c['osm'],c['la'],c['lo']]
    w.writerow(row)
    feats.append({'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':dict(zip(h[:-2],row[:-2]))})
open(R+'data/brussels_churches.csv','w').write(o.getvalue())
json.dump({'type':'FeatureCollection','features':feats},open(R+'data/brussels_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
ks=['pop','chg','u15','o65','etr','pov','sa','arr','ch','ppc','beyond','gap']
nm={'pop':'residents_2026','chg':'growth_2011_21_pct_per_year','u15':'aged_under_15_pct','o65':'aged_65_plus_pct','etr':'born_abroad_pct','pov':'born_outside_eu_pct','sa':'aged_15_64_not_in_work_pct','arr':'moved_from_abroad_past_year_pct','ch':'churches_per_10k','ppc':'residents_per_church_15min_walk','beyond':'beyond_15min_walk_pct','gap':'gap_index'}
o=io.StringIO();w=csv.writer(o,lineterminator='\n');w.writerow(['code','neighbourhood','name_fr','name_nl','commune','commune_fr','commune_nl','ranked']+[nm[k] for k in ks])
for f in D['nta']['features']:
    p=f['properties'];w.writerow([p['id'],p['n'],p['nf'],p['nn'],p['b'],p['bf'],p['bn'],'yes' if p['m']['gap'][0] is not None else 'no']+[('' if p['m'].get(k,[None])[0] is None else p['m'][k][0]) for k in ks])
open(R+'data/brussels_neighbourhoods.csv','w').write(o.getvalue())
print('ok')
