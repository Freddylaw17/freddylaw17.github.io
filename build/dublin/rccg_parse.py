# RCCG Ireland Dublin parish list (rccgireland.org/dublin, rendered text): keep parish name + meeting address only.
import re,json
L=[l.strip() for l in open('/tmp/dub/raw/rccg_dub.txt')]
out=[]
for i,l in enumerate(L):
    if l.startswith('Parish Address'):
        a=re.sub(r'^Parish Address\s*:\s*','',l).strip()
        # name = nearest earlier non-empty line that is not a field line
        j=i-1
        while j>0 and (not L[j] or re.match(r'^(Pastor|Telephone|Tel|Email|Website|Church Website|Service Times)',L[j],re.I) or re.match(r'^[+\d ()/]+$',L[j])): j-=1
        out.append({'n':L[j],'a':re.sub(r'\s+',' ',a).replace(' ,',',')})
json.dump(out,open('/tmp/dub/work/rccg.json','w'),ensure_ascii=False,indent=0)
print(len(out));[print(x) for x in out]
