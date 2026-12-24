import json,sys
for src,dst in [('/home/user/site/frankfurt/index.html','/tmp/mo/fr_en_nodata.html'),('/home/user/site/frankfurt/de/index.html','/tmp/mo/fr_de_nodata.html'),('/home/user/site/vienna/index.html','/tmp/mo/vi_en_nodata.html')]:
    s=open(src).read();k=s.index('const D=')+8
    obj,end=json.JSONDecoder().raw_decode(s,k)
    open(dst,'w').write(s[:k]+'__D__'+s[k+end-k:])
    print(dst,len(s),end-k)
