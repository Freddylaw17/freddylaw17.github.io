import re,sys,json;sys.path.insert(0,'/tmp/jlm/build')
import importlib,jlm_dict,jlm_extra
from ar_dict import AR as A0
AR={**A0,**jlm_dict.AR,**jlm_extra.AR};HE={**jlm_dict.HE,**jlm_extra.HE}
s=open('/home/user/freddylaw17.github.io/jerusalem/index.html').read()
b=s.index('<body');di=s.index('const D=')+8
_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S)]
lf=[x for x in blocks if 'Leaflet 1.9.4' in s[x[0]:x[0]+200]][0]
fi=s.index('function findings(){');fj=s.index('/* ---------- views, panels, controls */')
seg=s[b:lf[0]]+'\0'+s[de:fi]+'\0'+s[fj:]
seen=set()
for a in re.findall(r"[^'\"<>`\0]+",seg):
    if a in seen: continue
    seen.add(a)
    if not re.search(r"[A-Za-z]{2,}",a): continue
    t=a.strip()
    if re.search(r"[{};=]|=>|\bconst\b|function|\$\(|\.(map|filter|forEach|join|length|toFixed|textContent|innerHTML)\b",t): continue
    if re.fullmatch(r"[a-z0-9_.#:\- ]+",t) or re.fullmatch(r"[a-z]+[A-Z]\w*",t): continue
    if a in AR and a in HE: continue
    print(('A' if a not in AR else '-')+('H' if a not in HE else '-'),repr(a))
