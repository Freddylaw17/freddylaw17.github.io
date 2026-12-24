# merge overpass XML tiles into one id-sorted, de-duplicated OSM XML file (overpass "qt" output is not id-ordered)
import glob,sys,xml.etree.ElementTree as ET
O={'node':{},'way':{},'relation':{}}
for f in ['/tmp/ks/raw/kin1.osm']+sorted(glob.glob('/tmp/ks/raw/h*.osm')):
    for ev,el in ET.iterparse(f):
        if el.tag in O:
            O[el.tag][int(el.get('id'))]=ET.tostring(el,encoding='unicode');el.clear()
with open('/tmp/ks/raw/kin_all.osm','w') as w:
    w.write("<?xml version='1.0' encoding='UTF-8'?>\n<osm version='0.6'>\n")
    for t in ('node','way','relation'):
        for k in sorted(O[t]): w.write(O[t][k].strip()+'\n')
    w.write('</osm>\n')
print({t:len(v) for t,v in O.items()})
