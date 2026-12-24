# Read each church's own website (home page) and look for a named denomination or network: a network counts when its name
# appears at least twice in the page text, or once in the title / meta description / an "affiliated / member of / part of" phrase.
import json,re,html,os,sys,importlib.util,collections
B='/mnt/project-files/johannesburg-church-map/build/'
s=importlib.util.spec_from_file_location('cl',B+'classify.py');cl=importlib.util.module_from_spec(s);s.loader.exec_module(cl)
C=json.load(open('/tmp/jhb/work/churches.json'))['cong']
L=[l.split(' ',1) for l in open('/tmp/jhb/raw/webcheck.txt').read().split('\n') if l]
EXTRA=[(r'ACTS 29','V','Acts 29 Network'),(r'BAPTIST UNION','B','Baptist Union of Southern Africa'),(r'EVANGELICAL ALLIANCE','',''),(r'INTERNATIONAL FELLOWSHIP OF CHRISTIAN CHURCHES|\bIFCC\b','K','International Fellowship of Christian Churches'),
 (r'\bTEAM CHURCHES|THE TEAM NETWORK','K','TEAM Churches'),(r'ASSOCIATION OF VINEYARD','K','Vineyard Churches'),(r'CHURCHES OF CHRIST','V','Churches of Christ'),(r'NEWFRONTIERS','K','Newfrontiers'),(r'FAITH BIBLE CHURCH NETWORK','K','Faith Bible Church network'),
 (r'LIVING WATERS CHURCH INTERNATIONAL','K','Living Waters Church International')]
NETS=cl.NETC+[(re.compile(p),f,n) for p,f,n in EXTRA if f]
out={}
for i,u in L:
    fn='/tmp/jhb/raw/web/%s.html'%i
    if not os.path.exists(fn): continue
    s=open(fn,errors='ignore').read()[:2000000]
    head=' '.join(re.findall(r'<title>(.*?)</title>|<meta[^>]+(?:description|og:site_name)[^>]+content="([^"]*)"',s,re.S and re.I).__str__().split())
    t=cl.norm(html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>','',s,flags=re.S|re.I)))
    t=re.sub(r'<[^>]+>',' ',t);T=cl.norm(re.sub(r'<[^>]+>',' ',html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>','',s,flags=re.S|re.I))))
    hn=cl.norm(html.unescape(head))
    aff=' '.join(m.group(0) for m in re.finditer(r'(AFFILIATED|MEMBER (CHURCH )?OF|PART OF|A (CONGREGATION|CHURCH|LOCAL ASSEMBLY|BRANCH) OF|UNDER THE COVERING OF|IN PARTNERSHIP WITH|ASSOCIATED WITH)[A-Z ]{0,90}',T))
    best=None
    for r,f,n in NETS:
        k=len(r.findall(T))
        if k>=2 or r.search(hn) or r.search(aff):
            sc=k+5*bool(r.search(hn))+5*bool(r.search(aff))
            if not best or sc>best[0]: best=(sc,f,n)
    if best: out[u.strip()]=[best[1],best[2],best[0]]
json.dump(out,open('/tmp/jhb/work/webdenom.json','w'),ensure_ascii=False,indent=0)
print(len(out));print(collections.Counter(v[1] for v in out.values()).most_common(40))
for k,v in list(out.items())[:80]: print(k,'->',v)
