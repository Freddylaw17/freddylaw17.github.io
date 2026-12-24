import re
AB={'road':'rd','street':'st','avenue':'ave','av':'ave','parade':'pde','close':'cl','place':'pl','highway':'hwy','drive':'dr','crescent':'cres','cr':'cres','boulevard':'bvd','boulevarde':'bvd','blvd':'bvd','circuit':'cct','terrace':'tce','lane':'la','ln':'la','court':'ct','grove':'gr','square':'sq','parkway':'pwy','esplanade':'esp','circle':'cir','walk':'wk','gardens':'gdns','promenade':'prom','approach':'app','chase':'ch','broadway':'bdwy','cres':'cres','rd':'rd','st':'st','ave':'ave','pde':'pde','cl':'cl','pl':'pl','hwy':'hwy','dr':'dr','bvd':'bvd','cct':'cct','tce':'tce','la':'la','ct':'ct','gr':'gr','sq':'sq','way':'way','esp':'esp','mall':'mall','row':'row','rise':'rise','view':'vw','vw':'vw','loop':'loop','mews':'mews','cres.':'cres','pkwy':'pwy','pwy':'pwy','gdns':'gdns','prom':'prom','wy':'way','crs':'cres','cnr':'cnr'}
def parse(a):
    a=a.replace(',',' ')
    a=re.sub(r"^\s*(unit|u|suite|ste|shop|level|lvl|l|factory|building|bldg|office)\s*[\w.]+\s+",'',a,flags=re.I)
    a=re.sub(r"\b\w+\s*/\s*(?=\d)",'',a)
    toks=a.split()
    for i,t in enumerate(toks):
        m=re.match(r'^(\d+)[a-zA-Z]?(?:-\d+[a-zA-Z]?)?$',t)
        if not m: continue
        for j in range(i+2,min(len(toks),i+6)+1):
            ty=toks[j-1].lower().strip('.')
            if ty in AB and j-1>i+1:
                nm=' '.join(x.lower().replace("'","") for x in toks[i+1:j-1])
                nm=re.sub(r'^(saint) ','st ',nm); nm=re.sub(r'^(mount) ','mt ',nm)
                return m.group(1),nm+' '+AB[ty]
    return None
