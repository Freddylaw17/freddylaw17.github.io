# clean the merged list: drop wayside shrines and non-church buildings, fill families from names and checked websites
import json,re,collections
W='/tmp/vi/'
D=json.load(open(W+'churches0.json'));C=D['cong']
SHRINE=re.compile(r'wegkapelle|nepomuk|kreuz-?kapelle|pestkapelle|ged[äa]chtniskapelle|kandlkapelle|urselbrunnen|hummel-kapelle|g[öo]ppelkreuz|fieberkreuz|bildstock|naschmarktkapelle|sisi-kapelle|kreuzbergkapelle|^kapelle$|^ehem|friedhofskapelle',re.I)
INST=re.compile(r'friedhof|spital|krankenhaus|klinik|pflege|wohnheim|pensionist|senioren|altersheim|hospiz|aufbahrung|schlosskapelle|schulkapelle|gymnasium|internat|justizanstalt|gef[äa]ngnis|kaserne|flughafen|sanatorium|geriatr|hospital|haus der barmherzigkeit|caritas socialis|kurhaus',re.I)
NOTCH=re.compile(r'provinzialat|sozialzentrum|superint|pilgerzentrum|raum der stille|hilfszentrum|aleviten|kammerkapelle|haus und kapelle der kongregation|bibelzentrum',re.I)
GONE={'Schwarzspanierkirche':'no longer a church','Florianikirche':'demolished 1965','Evangeliumsgemeinde':'moved: the FKÖ directory lists it at Karl-Popper-Straße 16'}
# families checked on the church's own website or directory entry (23 Dec 2026)
MAN={'Beacon of Hope':('I',''),'Trinity Cristian Centre':('I',''),'Bethlehem':('V','Russian-speaking evangelical congregation (website russische-gemeinde.wien)'),
     'Jelka':('X',''),'Christliches Zentrum Wien':('V','Elaia Christian Communities (ECG), member of the Free Churches in Austria (website czw.at)')}
drop=[];keep=[]
for c in C:
    n=c['n'] or c.get('n_sw') or c.get('n_dir') or ''
    if INST.search(n) and c['g'] in ('C',None,'E','O'): drop.append((n,'hospital, cemetery, care-home, school or other institutional chapel'));continue
    if NOTCH.search(n) or SHRINE.search(n) or n in GONE: drop.append((n,GONE.get(n,'shrine or not a church')));continue
    if c['srcs']==['wd'] and not c.get('rel'): drop.append((n,'Wikidata only, no religion stated'));continue
    if not n and not c.get('g') and not c.get('den'): drop.append(('(no name)','OpenStreetMap point with no name or denomination'));continue
    if n in MAN:
        c['g'],note=MAN[n];c['note']=note
        if note and not c.get('den'): c['den']=note
    if not c.get('g'):
        if re.search(r'kapelle|kirche',n,re.I): c['g']='C'
        elif c.get('den')=='evangelical': c['g']='V'
        elif c.get('den')=='seventh_day_adventist': c['g']='D'
        else: c['g']='X'
    if not n:
        c['n']={'C':'Catholic chapel','D':'Adventist church','V':'Evangelical free church','E':'Protestant church'}.get(c['g'],'Church')+' (no name on OpenStreetMap)'
    keep.append(c)
print('kept',len(keep),'dropped',len(drop));print(collections.Counter(c['g'] for c in keep))
for c in keep:
    if c['g'] in('I','X'): print(c['g'],c['n'],c.get('w'),c['srcs'])
json.dump(dict(cong=keep,drop=drop,excl=D['excl']),open(W+'churches1.json','w'),ensure_ascii=False,indent=0)
