# Language button keeps the map view: pass centre+zoom as #mv=lat,lng,z and apply it on load (Warsaw pattern).
import sys
HEAD='<script id="mvkeep">window.MV=new URLSearchParams(location.hash.slice(1)).get(\'mv\');</script>'
TAIL=("<script id=\"mvkeep-js\">(function(){const v=window.MV;if(v){const a=v.split(',').map(Number);"
 "if(a.length==3&&a.every(isFinite))map.setView([a[0],a[1]],a[2],{animate:false})}"
 "const b=document.getElementById('langsw');if(b)b.addEventListener('click',e=>{e.preventDefault();"
 "const p=new URLSearchParams(location.hash.slice(1));p.delete('mv');const c=map.getCenter();"
 "p.set('mv',c.lat.toFixed(5)+','+c.lng.toFixed(5)+','+map.getZoom());location.href=OTHER+'#'+p})})();</script>")
for f in sys.argv[1:]:
    s=open(f).read()
    if 'id="mvkeep"' in s: print('already',f);continue
    s=s.replace('</head>',HEAD+'</head>',1)
    i=s.index('<script src="../') if '<script src="../vendor/track.js"' in s else None
    k=s.index('vendor/track.js');k=s.rindex('<script',0,k)
    s=s[:k]+TAIL+'\n'+s[k:]
    open(f,'w').write(s);print('patched',f)
