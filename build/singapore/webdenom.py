import json,re,glob,collections
W='/tmp/sg/'
P=[('Assemblies of God','T',r'assembl(y|ies) of god'),('Foursquare','T',r'foursquare'),('Full Gospel','T',r'full gospel business|full gospel assembly'),
   ('Baptist Convention','B',r'baptist convention|southern baptist|independent baptist|fundamental baptist|\bbaptist church\b'),
   ('Methodist','M',r'methodist church in singapore|\bmethodist\b'),('Anglican','E',r'anglican|diocese of singapore'),('Lutheran','L',r'lutheran'),
   ('Evangelical Free','F',r'evangelical free church'),('Bible-Presbyterian','V',r'bible[- ]presbyterian'),('Presbyterian','P',r'presbyterian church in singapore|synod|\bpresbyterian\b'),
   ('Reformed','P',r'\breformed\b'),('Brethren','R',r'brethren|gospel hall'),('Church of Christ','I',r'churches of christ'),
   ('Charismatic/Pentecostal','T',r'pentecostal|charismatic|spirit-filled|apostolic network'),('Nazarene','I',r'nazarene'),('Salvation Army','I',r'salvation army'),('Mennonite','I',r'mennonite'),
   ('Christian and Missionary Alliance','I',r'christian (and|&) missionary alliance|\bc&ma\b'),('Evangelical Covenant','I',r'evangelical covenant'),('Vineyard','T',r'vineyard church'),('Church of God','T',r'church of god \(cleveland|church of god, cleveland')]
ind={i:n for i,n,w in json.load(open(W+'ind.json'))}
res={}
for f in glob.glob(W+'web/*.json'):
    i=f.split('/')[-1][:-5]; d=json.load(open(f))
    hits=collections.Counter();snip={}
    for u,t in d['pages'].items():
        for lab,g,rx in P:
            for m in re.finditer(rx,t,re.I):
                hits[lab]+=1
                snip.setdefault(lab,(u,t[max(0,m.start()-120):m.end()+120]))
    res[i]=(sum(len(t) for t in d['pages'].values()),hits.most_common(),snip)
json.dump(res,open(W+'webhits.json','w'))
for i,(L,h,s) in sorted(res.items(),key=lambda x:x[1][1][0][1] if x[1][1] else 0,reverse=True):
    print(ind[i],'| chars',L,'|',h[:4])
    for lab,_ in h[:2]: print('    ',lab,':',s[lab][1][:220].replace('\n',' '))
