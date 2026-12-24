import json,subprocess,re,concurrent.futures as cf,os
C=json.load(open('/tmp/ky/churches.json'))
X=[c for c in C if c['g'] in('X','V','O') and c['w'] and not re.search(r't\.me|facebook|instagram|youtube|twitter|linktr|wikipedia',c['w'])]
P='/tmp/ky/raw/webpages.json'
res=json.load(open(P)) if os.path.exists(P) else {}
def get(c):
    r=subprocess.run(['curl','-sL','-m','20','-A','Mozilla/5.0',c['w']],capture_output=True)
    t=r.stdout.decode('utf8','ignore');t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S);t=re.sub(r'<[^>]+>',' ',t)
    return c['w'],t[:200000]
todo=[c for c in X if c['w'] not in res]
with cf.ThreadPoolExecutor(12) as ex:
    for w,t in ex.map(get,todo): res[w]=t
json.dump(res,open(P,'w'),ensure_ascii=False)
KW=[('P','ЄХБ|ЕХБ|баптист|Baptist'),('T',"п.ятидесятн|пятидесятн|ХВЄ|ХВЕ|Християн Віри Євангельської|христиан веры евангельской|повного Євангелія|полного Евангелия|харизмат|charismatic|Pentecostal|Assemblies of God|Асамблеї Божої|Нове покоління|Новое поколение|New Generation|Hillsong|Vineyard|Українська Євангельська Церква|Украинская Евангельская Церковь"),('L','пресвітеріан|пресвитериан|Presbyterian|лютеран|Lutheran|реформат'),('D','адвентист|Adventist'),('V','Церкви Христа|Churches of Christ|методист|Methodist|назарян|Nazarene|Євангельських християн|Евангельских христиан|Brethren|Біблійна церква|Bible Church'),('C','римо-катол|Roman Catholic'),('G','УГКЦ|Greek Catholic'),('A','Anglican|англікан|Church of England'),('U','ПЦУ|Православна церква України|Православной церкви Украины'),('M','УПЦ МП|Московського патріархату|church\\.ua|Блаженніший Онуфрій|Блаженнейший Онуфрий|Митрополит Онуфрій|Митрополит Онуфрий')]
out={}
for w,t in res.items():
    hits=sorted([(len(re.findall(rx,t,re.I)),g) for g,rx in KW if re.search(rx,t,re.I)],reverse=True)
    if hits and len(t)>500: out[w]=hits
json.dump(out,open('/tmp/ky/webden.json','w'))
for w,h in out.items(): print(w[:50],h)
