import re,sys
s=open(sys.argv[1]).read()
b=s[s.index('<body'):]
i=b.find('Leaflet 1.9.4')
if i>0: j=b.find('</script>',i);b=b[:b.rfind('<script',0,i)]+b[j:]
EN=re.compile(r"\b(the|and|of|with|to|is|are|in|on|for|from|by|not|this|or|per|churches|church|residents|areas|area|walk)\b")
seen=set()
for m in re.finditer(r"[^'\"<>`\0]+",b):
    t=m.group(0).strip()
    if len(t)<4 or t in seen: continue
    if re.search(r'^[\w.$]+\(|=>|\bfunction\b|[{};]|\bconst\b|\bvar\b|\breturn\b',t): continue
    if len(EN.findall(t))>=2 and not re.search(r'[ãõçáéíóúâêô]',t): seen.add(t);print(repr(t[:200]))
