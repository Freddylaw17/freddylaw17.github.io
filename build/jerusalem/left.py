import re,sys,json
for lang in ['ar','he']:
    s=open(f'/home/user/freddylaw17.github.io/jerusalem/{lang}/index.html').read()
    b=s.index('<body');di=s.index('const D=')+8
    _,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S)]
    lf=[x for x in blocks if 'Leaflet 1.9.4' in s[x[0]:x[0]+200]][0]
    fi=s.index('function findings(){');fj=s.index('/* ---------- views, panels, controls */')
    seg=s[b:lf[0]]+s[de:fi]+s[fj:]
    out=set()
    for a in re.findall(r"[^'\"<>`\0]+",seg):
        if re.search(r"[A-Za-z]{3,}[ ,][A-Za-z]{2,}",a) and not re.search(r"[(){};=]|\bconst\b|function|\.\w+\(",a): out.add(a.strip())
        elif re.fullmatch(r"\s*[A-Z][a-z]{3,}\s*",a): out.add(a.strip())
    print(lang,len(out))
    for a in sorted(out): print('  ',repr(a[:160]))
