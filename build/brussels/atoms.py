import re,sys
sys.path.insert(0,'/mnt/project-files/amsterdam-church-map/build')
from nl_dict import NL
src=open('/tmp/bx/site/en.html').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+'\0FA\0'+src[j:]
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
bstart=src.index('<body')
segs=src[bstart:lf[0]]+src[lf[1]:]
atoms=[]
for m in re.finditer(r"[^'\"<>`\0]+",segs):
    t=m.group(0)
    if t in NL and t not in atoms: atoms.append(t)
print(len(atoms),'of',len(NL),'NL atoms used')
import json;json.dump(atoms,open('/tmp/bx/atoms_used.json','w'),ensure_ascii=False,indent=0)
new=[]
for m in re.finditer(r"[^'\"<>`\0]+",segs):
    t=m.group(0)
    if t in NL or t in new: continue
    if re.search(r'[(){};=\[\]|&$]|=>|\\\\',t): continue
    if not re.search(r'[A-Za-z]{3,} [A-Za-z]{2,}',t) and not re.fullmatch(r'\s*[A-Z][a-z]+[a-z ,.:]*\s*',t): continue
    new.append(t)
print(len(new))
json.dump(new,open('/tmp/bx/atoms_new.json','w'),ensure_ascii=False,indent=0)
for t in new: print(repr(t))
