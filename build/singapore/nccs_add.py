# Mainstream NCCS member congregations missing from the register/OSM list (added 22 Dec 2026).
# Address and postcode: NCCS online church directory (directory.streamsoflife.sg, linked from nccs.org.sg).
import json,re
W='/tmp/sg/'
S={o['n'].strip():o for o in json.load(open(W+'sol/sol.json'))}
ADD=[ # directory name, family, denomination/network
 ('Hope Presbyterian Church','P','Presbyterian Church in Singapore'),('Orchard Road Presbyterian Church','P','Presbyterian Church in Singapore'),
 ('Aflame Family Centre','T','Assemblies of God of Singapore'),('Ebenezer Assembly','T','Assemblies of God of Singapore'),('God@Work','T','Assemblies of God of Singapore'),
 ('Lifeline Family Church','T','Assemblies of God of Singapore'),('New Destiny Fellowship International','T','Assemblies of God of Singapore'),('Smyrna Assembly','T','Assemblies of God of Singapore'),
 ('The Ark','T','Assemblies of God of Singapore'),('The Harvest Force','T','Assemblies of God of Singapore'),("The People's Church",'T','Assemblies of God of Singapore'),
 ('Ebenezer Evangelical Free Church','F','Evangelical Free Church of Singapore'),
 ('The Salvation Army - Changi Corps','I','The Salvation Army'),('The Salvation Army - Eratchippu Corps','I','The Salvation Army'),('The Salvation Army - William Booth Corps','I','The Salvation Army'),
 ('The Salvation Army - Singapore Central Corps','I','The Salvation Army'),('The Salvation Army - Bishan Chinese Corps','I','The Salvation Army'),('The Salvation Army - Balestier Corps','I','The Salvation Army'),
 ('Acts Centre (Extension Centre)','E','Anglican Diocese of Singapore'),('Westside Anglican Church (Extension Centre)','E','Anglican Diocese of Singapore'),
 ('Holy Resurrection Orthodox Cathedral Singapore','O','Orthodox (Ecumenical Patriarchate)'),('Saint Mark Coptic Orthodox Church Singapore','O','Coptic Orthodox Church'),
 ("St Mary's Jacobite Syrian Cathedral",'O','Jacobite Syrian Christian Church'),
 ('Immanuel Congregation (Singapore)','I','Independent (NCCS congregational member)'),('Ebenezer Malayalam Fellowship (Singapore)','I','Independent (NCCS congregational member)'),
 ('Khush Khabri Fellowship','I','Independent (NCCS congregational member)'),('RiverPlace Church','I','Independent (NCCS congregational member)'),
 ('World Revival Prayer Fellowship','I','Independent (NCCS congregational member)'),('Sacred Grace NewLife Church','I','Independent (NCCS member)'),
 ('The Evolution','I','Independent (NCCS member)'),('Thai Good News Centre','I','Independent (NCCS member)'),('Covenant Vision Christian Church','I','Independent (NCCS member)'),
 ('Bethesda Christian Centre','I','Independent (NCCS congregational member)'),
]
ADDR=json.load(open(W+'osm/addr.json')); PCS=json.load(open(W+'osm/postcodes.json'))
pc4={}
for p,v in PCS.items(): pc4.setdefault(p[:4],[]).append(v)
out=[]
for n,g,dm in ADD:
    o=S[n]; a=re.sub(r'\s+',' ',(o['a'] or '')).strip(' .,'); z=(o['z'] or '').strip()
    hn=re.match(r'(?:blk\s*)?(\d+[A-Za-z]?)\s+(.+?)(?:,|#|$)',a,re.I)
    la=lo=None;p='none'
    if z in PCS: (la,lo),p=PCS[z],'postcode'
    elif hn and (hn.group(1).upper()+'|'+hn.group(2).strip().upper()) in ADDR: (la,lo),p=ADDR[hn.group(1).upper()+'|'+hn.group(2).strip().upper()],'address'
    elif z[:4] in pc4 and len(pc4[z[:4]])>=3:
        ys=sorted(q[0] for q in pc4[z[:4]]); xs=sorted(q[1] for q in pc4[z[:4]])
        if ys[-1]-ys[0]<0.01 and xs[-1]-xs[0]<0.01: la,lo,p=ys[len(ys)//2],xs[len(xs)//2],'postcode area'
    MAN={'Hope Presbyterian Church':(1.3122283,103.9011416,'street'),'The Salvation Army - Singapore Central Corps':(1.3609926,103.8425284,'building'),'The Salvation Army - Bishan Chinese Corps':(1.3609926,103.8425284,'building'),
         'Acts Centre (Extension Centre)':(1.291384,103.824127,'street'),'The Salvation Army - Changi Corps':(1.3532532,103.9651189,'building')}  # Nominatim / OSM node 395054494
    if la is None and n in MAN: la,lo,p=MAN[n]
    if a.lower() in ('sunday worship venue',''): a=''
    nm=re.sub(r'^The Salvation Army - (.*)$',r'The Salvation Army \1',n).replace(' (Extension Centre)','')
    w=(o['w'] or '').strip()
    out.append(dict(id='N'+str(o['id']),n=nm,g=g,dm=dm,a=(a+(', '+z if z and z not in a else '')).strip(', '),z=z,la=la,lo=lo,p=p,w=w,lang=o['lang']))
json.dump(out,open(W+'nccs_add.json','w'),indent=0)
import collections;print(len(out),collections.Counter(x['p'] for x in out));print([ (x['n'],x['a']) for x in out if x['la'] is None])
