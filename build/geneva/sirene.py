# French register of religious associations (SIRENE, activity 94.91Z, active) for the 117 French communes
import json,pickle,urllib.request,time
U=pickle.load(open('/tmp/gva/units.pkl','rb'))
out=[]
for u in U:
    if u['country']!='FR': continue
    page=1
    while True:
        url=f"https://recherche-entreprises.api.gouv.fr/search?activite_principale=94.91Z&code_commune={u['insee']}&per_page=25&page={page}&etat_administratif=A"
        for t in range(5):
            try: d=json.loads(urllib.request.urlopen(url,timeout=60).read()); break
            except Exception as e: time.sleep(2+3*t)
        else: print('fail',u['insee']); break
        for r in d['results']:
            for e in r.get('matching_etablissements',[]):
                if e.get('commune')==u['insee'] or True:
                    out.append(dict(siren=r['siren'],nom=r['nom_complet'],sigle=r.get('sigle'),nj=r.get('nature_juridique'),date=r.get('date_creation'),siret=e.get('siret'),adr=e.get('adresse'),cp=e.get('code_postal'),com=e.get('commune'),la=e.get('latitude'),lo=e.get('longitude'),etat=e.get('etat_administratif'),siege=e.get('est_siege'),insee=u['insee']))
        if page>=d.get('total_pages',1): break
        page+=1
        time.sleep(0.15)
    time.sleep(0.15)
json.dump(out,open('/tmp/gva/raw/sirene.json','w'),ensure_ascii=False)
print(len(out))
