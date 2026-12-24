# List English text atoms of niamey/index.html (outside Leaflet and the findings/about block) with no French in the reused dictionaries.
import re,sys,json
sys.path.insert(0,'/mnt/project-files/brussels-church-map/build');sys.path.insert(0,'/mnt/project-files/luxembourg-church-map/build');sys.path.insert(0,'/mnt/project-files/kinshasa-church-map/build');sys.path.insert(0,'/tmp/nia/build')
from fr_dict import FR as DICT
from fr_lux import FRL
from fr_kin import FRK
DICT=dict(DICT);DICT.update(FRL);DICT.update(FRK)
try:
    from fr_nia import FRN;DICT.update(FRN)
except ImportError: pass
src=open('/home/user/freddylaw17.github.io/niamey/index.html').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+'\0FA\0'+src[j:]
i=src.index('\nconst D=');j=src.index(';\n',i);src=src[:i]+'\nconst D=\0'+src[j:]
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
bstart=src.index('<body')
left=[]
for seg in (src[bstart:lf[0]],src[lf[1]:]):
    for m in re.finditer(r"[^'\"<>`\0]+",seg):
        t=m.group(0)
        if t in DICT or t in left: continue
        if re.search(r'[{};=\[\]|&$]|=>|\\\\|\bfunction\b',t): continue
        if not re.search(r'[A-Za-z]{2,}',t): continue
        left.append(t)
json.dump(left,open('/tmp/nia/fr/left.json','w'),ensure_ascii=False,indent=0)
print(len(left))
