# run after page_en.py and page_pt.py
for p,R in [('/tmp/lx/site/en.html',[('OpenStreetMap only','open maps only'),('>open maps only</option>','>Open maps only</option>')]),
 ('/tmp/lx/site/pt.html',[('>Só OpenStreetMap</option>','>Só mapas abertos</option>'),("+' municipalities</button>","+' concelhos</button>")])]:
    s=open(p).read()
    for a,b in R: s=s.replace(a,b)
    open(p,'w').write(s)
