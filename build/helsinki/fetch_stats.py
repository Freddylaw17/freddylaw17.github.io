# Helsinki City Statistics (stat.hel.fi PxWeb Aluesarjat): residents, age, mother tongue, income quintile, unemployment, projection by osa-alue
import json,urllib.request
B='https://stat.hel.fi/api/v1/fi/Aluesarjat/'
def q(path,sel,out):
    body={"query":[{"code":c,"selection":{"filter":"item" if v!='*' else 'all',"values":v if v!='*' else ['*']}} for c,v in sel],"response":{"format":"json-stat2"}}
    r=urllib.request.Request(B+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    s=urllib.request.urlopen(r,timeout=180).read();open('/tmp/hl/raw/'+out,'wb').write(s);d=json.loads(s);print(out,d['id'],d['size'],d.get('updated'))
q('vrm/vaerak/alu_vaerak_004r.px',[('Osa-alue','*'),('Ikä',['ALL','0-6','7-12','13-15','65-']),('Vuosi',['2015','2020','2025'])],'pop_age.json')
q('vrm/vaerak/alu_vaerak_004p.px',[('Alue','*'),('Äidinkieli',['ALL','1','2','3']),('Ikä',['ALL']),('Vuosi',['2025'])],'lang.json')
q('tul/astul/alu_astul_011y.px',[('Alue','*'),('Kvintiilien määrittelyperuste',['SU']),('Tuloluokka',['ALL','1']),('Vuosi',['2024']),('Tiedot',['askun_hlo_lkm','askun_hlo_osuus'])],'quint.json')
m=json.loads(urllib.request.urlopen(B+'tyo/tyom/alu_tyom_003t.px').read());print([(v['code'],v['values'][:5],v['valueTexts'][:5],v['values'][-2:]) for v in m['variables']])
m=json.loads(urllib.request.urlopen(B+'vrm/vaenn/alu_vaenn_006c.px').read())
q('vrm/vaenn/alu_vaenn_006c.px',[('Laatimisvuosi ja vaihtoehto',['PER25']),('Äidinkieli',['ALL']),('Alue','*'),('Ikä',['ALL']),('Vuosi',['2025','2030','2035'])],'proj.json')
