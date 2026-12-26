    i=app.index('const MEAS={');j=app.index('const PCT=')
    RS=t('INS (National Institute of Statistics): 2021 census 1 km grid placed on residential buildings, scaled to sector and commune census totals and to the INS estimate for 1 January 2025','INS: grila de 1 km a recensământului din 2021, repartizată pe clădirile de locuit, ajustată la totalurile recensământului pe sectoare și comune și la estimarea INS pentru 1 ianuarie 2025')
    CA=t('Churches and access','Biserici și acces');PE=t('People','Populație');GR=t('Growth','Creștere')
    M=[('none',t('No colour (plain map)','Fără culoare (hartă simplă)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Indicele golurilor de prezență a Bisericii (0–100)'),'',t(f"Two parts, each ranked 0–100 across the {NR} areas with 1,000 or more residents, then averaged: residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap an area for its rank range",f"Două părți, fiecare clasată 0–100 între cele {NR} zone cu cel puțin 1.000 de locuitori, apoi mediate: locuitori pe biserică la 15 minute de mers pe jos și creșterea. Mai mare = gol mai mare. Atingeți o zonă pentru intervalul locului"),'Church Presence Gap Index'),
     ('ppc',t('Residents per church within a 15-minute walk','Locuitori pe biserică la 15 minute de mers pe jos'),'',t('Two-step floating catchment on the Overture Maps street and path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Metoda bazinului mobil în doi pași (2SFCA) pe rețeaua de străzi și alei Overture Maps, 1.200 m, de la locuitorii repartizați pe clădiri. Peste 50.000 înseamnă că puțini locuitori pot ajunge la vreo biserică'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Locuitori fără nicio biserică de pe această hartă la 15 minute de mers pe jos, %'),'%',t('1,200 m on the street and path network from homes to churches on this map','1.200 m pe rețeaua de străzi și alei de la locuințe la bisericile de pe hartă'),CA),
     ('walk',t('Average walk to the nearest church, metres','Distanța medie până la cea mai apropiată biserică, metri'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Media distanței pe rețea de la locuințe, ponderată cu locuitorii, maximum 5 km'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Biserici de pe hartă la 10.000 de locuitori'),'',t('Churches placed in the area, residents on 1 January 2025','Bisericile din zonă, locuitori la 1 ianuarie 2025'),CA),
     ('pop',t('Residents (1 January 2025, estimate)','Locuitori (1 ianuarie 2025, estimare)'),'',RS,PE),
     ('dens',t('Residents per km²','Locuitori pe km²'),'',RS+t('; area from the boundary','; suprafața după limită'),PE),
     ('kid',t('Children aged 0–14, %','Copii de 0–14 ani, %'),'%',t('2021 census 1 km grid (Eurostat), placed on residential buildings','Grila de 1 km a recensământului din 2021 (Eurostat), repartizată pe clădirile de locuit'),PE),
     ('old',t('Residents aged 65 and over, %','Locuitori de 65 de ani și peste, %'),'%',t('2021 census 1 km grid (Eurostat), placed on residential buildings','Grila de 1 km a recensământului din 2021 (Eurostat), repartizată pe clădirile de locuit'),PE),
     ('chg',t('Residents, change 2011–2021','Schimbarea numărului de locuitori, 2011–2021'),'%',t('2011 and 2021 census 1 km grids placed on buildings and scaled to sector and commune census totals. Blank where fewer than 1,000 lived there in 2011','Grilele de 1 km ale recensămintelor din 2011 și 2021, repartizate pe clădiri și ajustate la totalurile pe sectoare și comune. Gol unde în 2011 locuiau mai puțin de 1.000 de persoane'),GR),
     ('chg21',t('Moved in during the year before the 2021 census, %','Mutați în anul dinaintea recensământului din 2021, %'),'%',t('Share of residents whose usual residence one year before the census (1 December 2021) was elsewhere in Romania or abroad. 2021 census 1 km grid (Eurostat)','Ponderea locuitorilor a căror reședință obișnuită cu un an înainte de recensământ (1 decembrie 2021) era în altă parte în România sau în străinătate. Grila de 1 km a recensământului din 2021 (Eurostat)'),GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','chg21','kid','old'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","k=='chg'?(v>0?'+':'')+nf(v,1)+(LOC=='ro-RO'?'\u00a0%':'%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[44.28,25.88],[44.66,26.38]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[44.0,25.5],[45.0,26.8]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data: INS and Eurostat census grid, Archdiocese of Bucharest, Roman Catholic Archdiocese of Bucharest, CIMEC register, Overture Maps, Wikidata','Date: INS și grila Eurostat a recensământului, Arhiepiscopia Bucureștilor, Arhiepiscopia Romano-Catolică de București, repertoriul CIMEC, Overture Maps, Wikidata')+", © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','la clădirea bisericii, ca în OpenStreetMap.'),
        'address':t('at the address in the church body’s list; not on OpenStreetMap yet.','la adresa din lista cultului; încă nu apare în OpenStreetMap.'),
        'street':t('on the street of the address in the church body’s list (the house number could not be placed); not on OpenStreetMap yet, so the dot may be a few hundred metres off.','pe strada adresei din lista cultului (numărul nu a putut fi localizat); încă nu apare în OpenStreetMap, deci punctul poate fi deplasat cu câteva sute de metri.'),
        'listing':t('at the place listed on Overture Maps (from Meta and Microsoft listings); no address is shown because the listing gives none that was checked.','la locul din Overture Maps (din listările Meta și Microsoft); adresa nu este afișată pentru că nu a fost verificată.'),
        'village':t('at the centre of the village named in the list; the church is somewhere in that village.','în centrul satului din listă; biserica se află undeva în acel sat.'),
        'none':t('not placed on the map.','neplasată pe hartă.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Regionalbahnhof'?'"+t('Rail station','Gară sau haltă')+"':s[3].replace(/\\bM(\\d)/g,'"+t('Metro ','Metrou ')+"M$1'))"
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/bucharest"+('/ro' if ru else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='bucharest_"+t('church_map','harta_bisericilor')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','două surse')+"':'"+t('one source','o sursă')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','stație')+"</span>'",app,1)
    app=app.replace('of its four parts',t('of its two parts','celor două părți ale sale'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Bucharest')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','două surse')+"':'"+t('one source','o sursă')+"'):k=='p'?(c.p=='building'?'"+t('building','clădire')+"':'"+t('listed address or place','adresă sau loc din listă')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','două surse')+"':'"+t('one source','o sursă')+"'",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*79500)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['dens','chg','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+(LOC=='ro-RO'?'\u00a0%':'%')")
    if ru: app=app.replace("const LOC='en-GB'","const LOC='ro-RO'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('Metro stations only (','Doar stațiile de metrou (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','stații')+"';")
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='bucharest_churches.csv'")
