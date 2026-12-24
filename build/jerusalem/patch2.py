s=open('jlm_page.py').read()
def R(a,b,n=1):
    global s
    c=s.count(a);assert c==n,(c,a[:100]);s=s.replace(a,b)
a=s.index('CARD=r"""');b=s.index('"""',a+10)+3
s=s[:a]+'''CARD=r"""'<dl><dt>Type</dt><dd>'+esc(c.kn)+'</dd>'+(c.nl?'<dt>Arabic name</dt><dd lang="ar" dir="rtl">'+esc(c.nl)+'</dd>':'')+(c.nh?'<dt>Hebrew name</dt><dd lang="he" dir="rtl">'+esc(c.nh)+'</dd>':'')+'<dt>Family</dt><dd>'+esc(c.fm)+'</dd>'+(c.dn?'<dt>Denomination or network</dt><dd>'+esc(c.dn)+'</dd>':'')+'<dt>Census area</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b):'not placed')+'</dd>'+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Source</dt><dd>'+(c.src=='os'?'OpenStreetMap and Overture Maps places':SRCN[c.ti])+'; family, denomination and type set by hand. It may have moved or closed; not checked on the street.</dd></dl>'+
  """'''+s[b:]
R("\"encodeURIComponent('Cairo')\"","\"encodeURIComponent('Jerusalem')\"")
R("\"'<h3>Its shiakha: '\"","\"'<h3>Its census area: '\"")
R("for Cairo churches, and this map does not estimate them.","for Jerusalem churches, and this map does not estimate them.")
R("\"' in the middle Cairo shiakha'\"","\"' in the middle Jerusalem census area'\"")
R("<div class=\\\"tag\\\">Shiakha · '+esc(n.b)+' district · '+esc(n.r)+'</div>\")","<div class=\\\"tag\\\">Census area · '+esc(n.b)+' · Jerusalem</div>\")")
i=s.index("'<dl><dt>Residents, 2025 (estimate)</dt>");j=s.index("</dl>'\"",i)+7
s=s[:i]+"'<dl><dt>Residents, Census 2022</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Area</dt><dd>'+n.km2.toFixed(2)+' km²</dd><dt>Majority religion of residents</dt><dd>'+esc(n.rel||'not published')+'</dd><dt>CBS statistical areas</dt><dd>'+n.sa.join(', ')+'</dd>'+ntaRows(n,['dens','young','wage','nocar','deg','grow'])+'</dl>'\""+s[j:]
i=s.index("'<div class=\\\"ednote\\\">Residents and growth are WorldPop estimates");j=s.index("</div>'\"",i)+7
s=s[:i]+"'<div class=\\\"ednote\\\">Residents, wage, cars, degrees, age and majority religion: Israel Central Bureau of Statistics, Census 2022, by statistical area. Growth: WorldPop estimates (a rough guide). The area lies inside the Jerusalem municipal boundary used by the census.</div>'\""+s[j:]
R("\"'<p>Fewer than 1,000 residents (2025 estimate). Not ranked.</p>'\"","\"'<p>Fewer than 1,000 residents in the 2022 census, so no area figures are shown.</p>'\"")
R("\"const cols=[['n','Church'],['g','Family'],['dn','Network'],['b','district'],['nt','Shiakha'],['a','Address'],['ti','Source'],['p','Placed']];\"","\"const cols=[['n','Church'],['g','Family'],['dn','Network'],['kn','Type'],['b','Quarter'],['nt','Census area'],['ti','Source'],['p','Placed']];\"")
R("\"const h=['name','name_arabic','family','network','source','address','district','shiakha','placed','website','latitude','longitude'];\"","\"const h=['name','name_arabic','name_hebrew','type','family','network','source','quarter','census_area','placed','website','latitude','longitude'];\"")
R("\"[c.n,c.nl||'',c.fm,c.dn,SRCN[c.ti],c.a,c.b,c.nt,c.p,c.w,c.la,c.lo]\"","\"[c.n,c.nl||'',c.nh||'',c.kn,c.fm,c.dn,SRCN[c.ti],c.b,c.nt,c.p,c.w,c.la,c.lo]\"")
R("\"a.download='cairo_churches.csv'\"","\"a.download='jerusalem_churches.csv'\"")
R("\"$('#xst').options[2].textContent='Metro, monorail and LRT stations only ('\"","\"$('#xst').options[2].textContent='Railway stations only ('\"")
R("' Cairo churches with a source'\"","' Jerusalem churches with a source'\"")
R("open('/tmp/cai/build/site_text.js')","open('/tmp/jlm/build/site_text.js')")
a=s.index("head=f'''");b=s.index("head=head.replace('DESC',desc)")
s=s[:a]+open('/tmp/jlm/build/head_part.txt').read()+s[b:]
R('("Fade wards with few or no residents","Fade shiakhas with few or no residents"),("Details of the selected church or ward","Details of the selected church or shiakha")','("Fade wards with few or no residents","Fade census areas with few or no residents"),("Details of the selected church or ward","Details of the selected church or census area")')
i=s.index('for o_,n_ in [("Tap a ward for its rank range"');j=s.index("]:",i)+2
s=s[:i]+'for o_,n_ in [("Each dot is a ward: first measure","Each dot is a census area: first measure"),("\' wards in the highest quarter on both","\' census areas in the highest quarter on both"),("\' wards the two \'","\' census areas the two \'"),("Zoom to this ward","Zoom to this census area")]:'+s[j:]
R("page=head+style","a=a.replace(\"m:'gap'\",\"m:'beyond'\",1).replace(\"if(S.m!='gap')p.set('m',S.m)\",\"if(S.m!='beyond')p.set('m',S.m)\",1)\nx=a.index(\"(gr?'<h3>Church Presence Gap Index</h3>\");y=a.index(\"<p class=\\\\\"hint\\\\\">Not ranked.</p>')+\",x)+len(\"<p class=\\\\\"hint\\\\\">Not ranked.</p>')+\");a=a[:x]+a[y:]\npage=head+style")
R('data-map="Cairo"','data-map="Jerusalem"')
s=s[:s.index("os.makedirs(R+'cairo/data'")]+open('/tmp/jlm/build/tail_part.txt').read()
open('jlm_page.py','w').write(s)
