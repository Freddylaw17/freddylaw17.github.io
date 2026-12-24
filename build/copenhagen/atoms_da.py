import re,json,sys
def atoms(p):
    s=open(p).read()
    b=s.index('<body');lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    seg=s[b:lf.start()]+'\0'+s[de:]
    out=set()
    for m in re.finditer(r"[^'\"<>`\0]+",seg):
        t=m.group(0);st=t.strip()
        if not re.search(r'[A-Za-z]{3}',t): continue
        if re.search(r'[{};=]|=>|\(\)|\bfunction\b|\.[a-z]+\(|\$\(|&&|\|\|',t) and not re.search(r'[A-Z][a-z]+ [a-z]+ [a-z]+',t): continue
        if re.fullmatch(r'[\w\-#.:/%,() ]*',st) and (' ' not in st) and not re.match(r'^[A-Z][a-z]',st): continue
        out.add(t)
    return out
E=atoms('/tmp/cp/page_en.html');Dd=atoms('/tmp/cp/page_da.html')
for a in sorted(E&Dd): print(repr(a))
