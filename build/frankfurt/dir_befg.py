# Baptist (BEFG) church finder: search results carry name, address and coordinates as JSON in the page
import re,html,urllib.parse,subprocess,json
UA='Mozilla/5.0'
def get(u): return subprocess.run(['curl','-sL','-m','60','-A',UA,u],capture_output=True,text=True).stdout
s=get('https://www.befg.de/der-befg/struktur/gemeinden')
f=s[s.index('class="tx-befg-institution-search"')-200:];f=f[:f.index('</form>')]
act=html.unescape(re.search(r'action="([^"]+)"',f).group(1))
hid=dict((html.unescape(a),html.unescape(b)) for a,b in re.findall(r'<input[^>]*type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"',f))
out={}
for q,d in [('60311 Frankfurt',100),('36037 Fulda',50),('35390 Gießen',50),('63739 Aschaffenburg',50),('67547 Worms',50),('64283 Darmstadt',50),('65549 Limburg',50),('36341 Lauterbach',50),('63897 Miltenberg',50)]:
    h=dict(hid);h['tx_befginstitution_pi1[searchRequest][search]']=q;h['tx_befginstitution_pi1[searchRequest][distance]']=str(d)
    t=get('https://www.befg.de'+act+'&'+urllib.parse.urlencode(h))
    m=re.search(r'BefgInstitutionSearchResult = (\[.*?\]);',t)
    rows=json.loads(m.group(1)) if m else []
    for r in rows: out[r['uid']]=r
    print(q,len(rows))
json.dump(list(out.values()),open('/tmp/fr/dirs/befg.json','w'),ensure_ascii=False)
print('total',len(out))
