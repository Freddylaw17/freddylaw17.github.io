# Enhetsregisteret (Brønnøysund): religious organisations (NACE 94.910) in Oslo, main units and sub-units (beliggenhetsadresse)
import json,subprocess
def pages(kind):
    out=[];p=0
    while True:
        u=f'https://data.brreg.no/enhetsregisteret/api/{kind}?kommunenummer=0301&naeringskode=94.910&size=200&page={p}'
        if kind=='underenheter': u=u.replace('kommunenummer','kommunenummer')
        d=json.loads(subprocess.run(['curl','-s','-m','60',u],capture_output=True,text=True).stdout)
        out+=d.get('_embedded',{}).get(kind,[]);tp=d['page']['totalPages'];p+=1
        if p>=tp: break
    return out
E=pages('enheter');U=pages('underenheter')
print(len(E),len(U))
json.dump(E,open('/tmp/os/raw/brreg_enheter.json','w'),ensure_ascii=False);json.dump(U,open('/tmp/os/raw/brreg_underenheter.json','w'),ensure_ascii=False)
