# Overture-only entries: placed at their listing ('address'); 8 whose listed address looked like a flat are moved to the parish centre ('area').
import json
C=json.load(open('/tmp/lx/churches0.json'));P={(c['n'],round(c['la'],5),round(c['lo'],5)):c['p'] for c in json.load(open('/tmp/lx/churches0_prev.json'))}
for c in C:
    if c['p']=='listing': c['p']=P.get((c['n'],round(c['la'],5),round(c['lo'],5)),'address')
json.dump(C,open('/tmp/lx/churches0.json','w'),ensure_ascii=False)
import collections;print(len(C),collections.Counter(c['p'] for c in C),collections.Counter(c['g'] for c in C))
