import re,json,sys
sys.path.insert(0,'/tmp/pr/build');from cs_strings import T
s=open('site_text.py').read()
head,body=s[:s.index('FORM=')],s[s.index('FORM='):]
seen=json.load(open('/tmp/pr/en_strings.json'))
idx={a:i for i,a in enumerate(seen)}
def rep(m,q):
    a=m.group(1);i=idx[a];en,cs=T[i];en=en or a
    for x in (en,cs):
        assert q not in x.replace('\\'+q,''),(i,x[:60])
    return 't(%s%s%s,%s%s%s)'%(q,en,q,q,cs,q)
body=re.sub(r"""t\('((?:[^'\\]|\\.)*)','((?:[^'\\]|\\.)*)'\)""",lambda m:rep(m,"'"),body)
body=re.sub(r'''t\("((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)"\)''',lambda m:rep(m,'"'),body)
R=[("ru=L=='pl'","ru=L=='cs'"),("LOC=='pl-PL'","LOC=='cs-CZ'"),("encodeURIComponent('Warsaw')","encodeURIComponent('Prague')"),
 ("data/warsaw_","data/prague_"),
 ("ntaRows(n,['dens','chg','chg21','kid','old'])","ntaRows(n,['dens','chg','chg21','need','kid','old','fb'])"),
 ("t('residents per church','obyvatel na kostel')+\" '+gr[3][0]+' · \"+t('growth','růst')+\" '+gr[3][1]+'","t('faith','víra')+\" '+gr[3][0]+' · \"+t('residents per church','obyvatel na kostel')+\" '+gr[3][1]+' · \"+t('growth','růst')+\" '+gr[3][2]+'"),
 ('"Growth = 2021–2025 only":t("Growth = 2021–2024 change only","Růst = jen změna 2021–2024"),"Only residents per church":t("Without the faith part","Bez části víra"),"Only growth":t("Without residents per church","Bez části obyvatel na kostel")',
  '"Growth = 2021–2024 only":t("Growth = 2021–2024 change only","Růst = jen změna 2021–2024"),"Without the faith part":t("Without the faith part","Bez části víra"),"Without residents per church":t("Without residents per church","Bez části obyvatel na kostel"),"Without growth":t("Without growth","Bez části růst")'),
]
for a,b in R:
    if a not in body: print('MISSING',a[:80]);continue
    body=body.replace(a,b)
body=body.replace("# Warsaw-specific card","# Prague-specific card").replace('(English and Polish)','(English and Czech)')
for w in ['Warsaw','Polish','pl-PL',"'pl'"]:
    for m in re.finditer(w,body): print('LEFT',w,body[max(0,m.start()-80):m.start()+40].replace('\n',' '))
open('pr_text.py','w').write(body)
