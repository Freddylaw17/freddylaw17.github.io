# Writes sao-paulo/data/: churches CSV + GeoJSON (same columns as the map's CSV button) and district figures CSV.
import json,csv,sys,os
SITE=sys.argv[1] if len(sys.argv)>1 else '/home/user/freddylaw17.github.io'
D=json.load(open('/tmp/sp/work/D.json'));out=SITE+'/sao-paulo/data/';os.makedirs(out,exist_ok=True)
NT=[f['properties'] for f in D['nta']['features']];FAM={f[0]:f[1] for f in D['fam']}
PLN={'census':'census address','censusa':'census block face','building':'church building','osm':'OpenStreetMap point','listing':'Overture listing'}
TIN={'c':'IBGE census address list','o':'OpenStreetMap only','v':'Overture Maps only'}
rows=[]
for r in D['cc']:
    n=NT[r[6]];cep=r[5][:5]+'-'+r[5][5:] if r[5] and len(r[5])==8 else (r[5] or '')
    rows.append(dict(name='Igreja (name not recorded)' if r[0]=='Igreja' else r[0],family=FAM[r[1]],denomination_or_network=D['nets'][r[2]-1][0] if r[2] else '',census_description=D['cens'][r[3]-1] if r[3] else '',
      address=r[4],cep=cep,subprefecture=n['b'],district=n['n'],district_code=n['id'],languages='; '.join(D['langs'][j] for j in r[14]),placed=PLN[r[9]],evidence=TIN[r[11]],website=r[10],
      latitude=r[7]/1e5,longitude=r[8]/1e5,osm_id=r[12]))
with open(out+'sao_paulo_churches.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
gj={'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[x['longitude'],x['latitude']]},'properties':{k:v for k,v in x.items() if k not in('latitude','longitude')}} for x in rows]}
json.dump(gj,open(out+'sao_paulo_churches.geojson','w'),ensure_ascii=False,separators=(',',':'))
M=[('pop','residents_2022'),('chg','change_per_year_2010_2022_pct'),('u15','aged_under_15_pct'),('o65','aged_60_or_over_pct'),('etr','black_or_mixed_race_pct'),('sa','favela_residents_pct'),('pov','mean_income_household_heads_brl'),('med','median_income_household_heads_brl'),('ch','churches_per_10000'),('ppc','residents_per_church_15min_walk'),('beyond','no_church_15min_walk_pct'),('gap','gap_index')]
with open(out+'sao_paulo_districts.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['district_code','district','subprefecture','region']+[b for a,b in M]+['gap_rank','gap_rank_low','gap_rank_high','part_need','part_residents_per_church','part_growth','churches_on_map'])
    cnt={}
    for r in D['cc']: cnt[r[6]]=cnt.get(r[6],0)+1
    for i,n in enumerate(NT):
        g=n.get('gr') or [None,None,None,[None,None,None]]
        w.writerow([n['id'],n['n'],n['b'],n['r']]+[n['m'][a][0] for a,b in M]+[g[0],g[1],g[2]]+g[3]+[cnt.get(i,0)])
print(len(rows),{k:os.path.getsize(out+k) for k in os.listdir(out)})
