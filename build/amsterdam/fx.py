import re,html,hashlib,os,subprocess,sys
D='/tmp/ams/pages/'
def get(u,t=30):
    f=D+hashlib.md5(u.encode()).hexdigest()
    if not os.path.exists(f):
        r=subprocess.run(['curl','-sL','-m',str(t),'-A','Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36',u],capture_output=True)
        open(f,'wb').write(r.stdout)
    return open(f,'rb').read().decode('utf-8','replace')
def text(s):
    t=re.sub(r'<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>','',s,flags=re.S|re.I)
    t=re.sub(r'<br\s*/?>',', ',t,flags=re.I)
    t=re.sub(r'<[^>]+>','\n',t);t=html.unescape(t)
    return [re.sub(r'\s+',' ',x).strip() for x in t.split('\n') if x.strip()]
PC=re.compile(r"([A-Z][A-Za-zÀ-ÿ'.\- ]{2,40}?\s\d{1,4}(?:\s?[a-zA-Z]{1,3}\b)?(?:\s?-\s?[\dA-Za-z]+)?)[\s,]+((?:1[01]\d\d|138\d)\s?[A-Z]{2})[\s,]+(Amsterdam(?:[- ]Zuidoost|[- ]Noord)?|Weesp|Driemond)")
def addrs(s):
    t=' '.join(text(s))
    return [(re.sub(r'\s+',' ',a).strip(' ,'),p.replace(' ','')[:4]+' '+p.replace(' ','')[4:].upper(),c) for a,p,c in PC.findall(t)]
def links(s,pat):
    return sorted(set(re.findall(r'href="('+pat+r')"',s)))
