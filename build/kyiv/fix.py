# Post-merge review (23 Dec 2026): remove Overture-only duplicates of churches already on the map, non-church points, and
# correct families where the name states the church body. Reads churches1_orig.json, writes churches1.json.
import json,math,re
W='/tmp/ky/'
J=json.load(open(W+'churches1_orig.json'));C=J['cong']
def d(a,b): return math.hypot((a['la']-b['la'])*111320,(a['lo']-b['lo'])*70900)
BAD=re.compile(r'колоколь|дзвіниц|центр допомоги|трапезн(?!а церк)|урочище Церковщина$|^Церковщина$|лавра$',re.I)
TR=str.maketrans({'ы':'и','э':'е','ё':'е','ъ':'','и':'і','е':'е'})
GEN={'різд','благ','міко','мікол','покр','троїц','успі','воск','возн','пет','павл','іоан','архі','арха','миха','мiха','пант','варв','кате','бори','глеб','глі','введ','спас','преп','геор','нико','серг','олек','ольг','анни'}
STOP={'храм','церк','церко','свят','свято','чест','ікон','іко','божо','божі','мате','прес','бого','собо','мона','пара','київ','киев','кіев','прав','укра','ново','вели','муче','прео','свті','сват'}
def stems(n):
    n=(n or '').lower().replace('владимир','володимир').replace('андреев','андріїв').replace('победон','побідон').replace('и','і').replace('ы','и').replace('е','е').replace('э','е').replace('ё','е').replace('ъ','')
    n=n.replace('николай','мікола').replace('нікола','мікола').replace('микол','мікол').replace('екатер','катер').replace('рождеств','різдв').replace('благовещ','благовіщ').replace('троиц','троїц').replace('тройц','троїц').replace('владимир','володимир').replace('андреев','андріїв').replace('победон','побідон')
    return {w[:4] for w in re.findall(r'[а-яіїєґ]{4,}',n)}-STOP
keep=[];dup=[];bad=[]
main=[c for c in C if c['srcs']!=['ov']]
for c in C:
    if c['srcs']==['ov']:
        if BAD.search(c['n'] or ''): bad.append(c['n']);continue
        ORT='MUOE'
        if any(d(c,m)<40 or (c['g'] in ORT and m['g'] in ORT and ((d(c,m)<250 and stems(c['n'])&stems(m['n'])) or (d(c,m)<1500 and (len(stems(c['n'])&stems(m['n']))>=2 or (stems(c['n'])&stems(m['n']))-GEN)))) for m in main): dup.append(c['n']);continue
        if any(d(c,k)<60 and stems(c['n'])&stems(k['n']) for k in keep if k['srcs']==['ov']): dup.append(c['n']);continue
    keep.append(c)
FIX=[(r'АЛЬФА Христианская|Святий Завіт','X'),(r'\(УПЦ КП\)|Київського патріархату','U'),(r'святого Йосафата','G'),(r'Древлеправослав|Архиепископии Синая','E')]
fixed=[]
for c in keep:
    for rx,g in FIX:
        if re.search(rx,c['n'] or '') and c['g']!=g: fixed.append((c['n'],c['g'],g));c['g']=g;c['ev']='name'
for c in keep:
    if 'sda' in c['srcs'] and c.get('w') and 'adventist' not in c['w']: fixed.append((c['n'],'website',c['w']));c['w']=''
J['cong']=keep;json.dump(J,open(W+'churches1.json','w'),ensure_ascii=False)
json.dump(dict(dup=dup,bad=bad,fixed=fixed),open(W+'fix_log.json','w'),ensure_ascii=False,indent=0)
print('in',len(C),'out',len(keep),'dup',len(dup),'bad',len(bad),'fixed',len(fixed));print(bad);print(dup[:40]);print(fixed)
