import re,json,sys
s=open('/home/user/site/warsaw/pl/index.html').read()
bstart=s.index('<body')
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in s[b[0]:b[0]+200]][0]
di=s.index('const D=')+8;_,dend=json.JSONDecoder().raw_decode(s[di:]);dend+=di
segs=s[bstart:lf[0]]+'\0'+s[dend:]
atoms={}
for m in re.finditer(r"[^'\"<>`\0]+",segs):
    t=m.group(0)
    if not re.search(r'[A-Za-z]{2}',t): continue
    if re.search(r'[ąęłńśźżĄĘŁŃŚŹŻ]',t): continue
    st=t.strip()
    if not st: continue
    # code-like heuristics
    if re.search(r'[{};=]|=>|\(\)|\bfunction\b|\.[a-z]+\(|\$\(|&&|\|\|',t) and not re.search(r'[A-Z][a-z]+ [a-z]+ [a-z]+',t): continue
    if re.fullmatch(r'[\w\-#.:/%,() ]*',st) and (' ' not in st) and not re.match(r'^[A-Z][a-z]',st): continue
    atoms[t]=atoms.get(t,0)+1
L=sorted(atoms)
json.dump(L,open('/tmp/wa/atoms.json','w'),ensure_ascii=False,indent=0)
print(len(L))
for a in L: print(repr(a))
