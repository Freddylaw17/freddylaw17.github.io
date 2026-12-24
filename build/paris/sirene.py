import subprocess,json,time,urllib.request,urllib.parse,os,sys
F='/tmp/pa/raw/sirene_9491.json'
st=json.load(open(F)) if os.path.exists(F) else {'out':{},'done':{}}
out=st['out']
for d in ['75','92','93','94']:
    if st['done'].get(d,0)>=10**6: continue
    p=st['done'].get(d,0)+1
    while True:
        u='https://recherche-entreprises.api.gouv.fr/search?'+urllib.parse.urlencode({'activite_principale':'94.91Z','departement':d,'per_page':25,'page':p,'etat_administratif':'A'})
        r=None
        for t in range(8):
            try:
                r=json.loads(subprocess.run(['curl','-s','-m','60',u],capture_output=True,text=True).stdout)
                if 'results' in r: break
                print('noresults',str(r)[:200],flush=True); r=None; time.sleep(5+t*5)
            except Exception as e: print('err',d,p,e,flush=True); time.sleep(2+t*2)
        if r is None: sys.exit('gave up')
        for x in r['results']: out[x['siren']]=x
        st['done'][d]=p
        if p%5==0: json.dump(st,open(F,'w'),ensure_ascii=False); print(d,p,r['total_pages'],len(out),flush=True)
        if p>=r['total_pages']: break
        p+=1; time.sleep(0.7)
    st['done'][d]=10**6
    print(d,'total',r['total_results'],len(out),flush=True)
    json.dump(st,open(F,'w'),ensure_ascii=False)
