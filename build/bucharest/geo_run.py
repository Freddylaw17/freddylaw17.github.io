import json,re,sys
sys.path.insert(0,'/tmp/bu/build');from geo import geocode,parse_ro
R=json.load(open('/tmp/bu/raw/arb_parishes_raw.json'))
out=[]
for p in R:
    if not re.search(r'Sector|Ilfov',p['pr']): continue
    a=re.sub(r'^Adres[ăa]:\s*','',p['contact'])
    ll,prec=geocode(a,'București' if 'Sector' in p['pr'] else '')
    out.append(dict(p,a=a,ll=ll,prec=prec))
json.dump(out,open('/tmp/bu/raw/arb_geo.json','w'),ensure_ascii=False,indent=0)
print('arb',len(out),sum(1 for o in out if o['ll']),flush=True)
C=json.load(open('/tmp/bu/raw/cimec_rows.json'));out=[]
for id_,jud,loc,name,rel in C:
    if rel=='Orthodox' or rel in ('Jehovah Witnesses','Mosaic','Moslem'):
        m=re.search(r'\((.*)\)',name);out.append(dict(id=id_,jud=jud,loc=loc,n=name,rel=rel,a=m.group(1) if m else '',ll=None,prec=None));continue
    m=re.search(r'\((.*)\)',name);a=m.group(1) if m else ''
    town='București' if jud=='Bucureşti' else re.sub(r'\s*\(.*','',loc).title()
    if a and not re.match(r'\s*\d',a): ll,prec=geocode(a+(', '+('sat '+town if jud!='Bucureşti' else 'București')),'București' if jud=='Bucureşti' else town)
    else: ll,prec=geocode('sat '+town) if jud!='Bucureşti' else (None,None)
    out.append(dict(id=id_,jud=jud,loc=loc,n=name,rel=rel,a=a,ll=ll,prec=prec))
json.dump(out,open('/tmp/bu/raw/cimec_geo.json','w'),ensure_ascii=False,indent=0)
print('cimec',len(out),sum(1 for o in out if o['ll']))
