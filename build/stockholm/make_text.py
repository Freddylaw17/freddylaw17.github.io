import re,json
exec(open('/tmp/st/build/st_tr.py').read())
s=open('/mnt/project-files/warsaw-church-map/build/site_text.py').read()
pat=re.compile(r"t\(('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"),('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")\)")
L=[l.split('\t',1)[1] for l in open('/tmp/st/en_strings.txt').read().split('\n')]
def q(x,quote): 
    return quote+x.replace('\\','\\\\').replace(quote,'\\'+quote)+quote
def rep(m):
    e=m.group(1);i=L.index(e);en,sv=TR[i];qu=e[0]
    return 't(%s,%s)'%(q(en,qu),q(sv,qu))
s=pat.sub(rep,s)
s=s.replace("ru=L=='pl'","ru=L=='sv'").replace("F['fam_pl']","F['fam_sv']").replace("F['okr_pl']","F['okr_sv']").replace("F['gap_pl']","F['gap_sv']").replace("F['qa_pl']","F['qa_sv']").replace("F['src_pl']","F['src_sv']").replace("F['drop_pl']","F['drop_sv']").replace("F['main_pl']","F['main_sv']")
s=s.replace("LOC=='pl-PL'","LOC=='sv-SE'").replace("encodeURIComponent('Warsaw')","encodeURIComponent('Stockholm')").replace('# Warsaw-specific','# Stockholm-specific')
# SL dict keys = this build's sensitivity labels
i=s.index('const SL="+json.dumps({');j=s.index('},ensure_ascii=False)',i)
keys=[(53,'Walk limit 10 minutes (800 m)'),(54,'Walk limit 20 minutes (1,600 m)'),(55,'Need = foreign background instead of low economic standard'),(56,'Without need'),(57,'Without residents per church'),(58,'Without growth')]
s=s[:i]+'const SL="+json.dumps({'+','.join('%s:t(%s,%s)'%(json.dumps(k,ensure_ascii=False),json.dumps(TR[n][0],ensure_ascii=False),json.dumps(TR[n][1],ensure_ascii=False)) for n,k in keys)+s[j:]
# three parts on the area card
old="t('residents per church','invånare per kyrka')+\" '+gr[3][0]+' · \"+t('growth','tillväxt')+\" '+gr[3][1]+'"
assert old in s,'parts'
s=s.replace(old,"t('need','behov')+\" '+gr[3][0]+' · \"+t('residents per church','invånare per kyrka')+\" '+gr[3][1]+' · \"+t('growth','tillväxt')+\" '+gr[3][2]+'")
# residents rows on area card
s=s.replace("ntaRows(n,['dens','chg','chg21','kid','old'])","ntaRows(n,['dens','chg','low','fb','kid','old'])")
assert "ntaRows(n,['dens','chg','low','fb','kid','old'])" in s
s=s.replace("t('Area (RegSO)','Område (RegSO)')","t('Area (RegSO)','Område (RegSO)')")
open('/tmp/st/build/st_site_text.py','w').write(s)
print('ok',len(s), 'Warsaw' in s, s.count('Warszaw'), s.count('MSI'))
for m in re.finditer(r'Warsaw|Warszaw|MSI|GUS|Poland|Polish',s): print(s[max(0,m.start()-80):m.end()+40].replace('\n',' '))
