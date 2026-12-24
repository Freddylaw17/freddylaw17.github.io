def body(N,NB,NH,NCOMM,NRES,NSEC):
    return f'''<body>
<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Dubai Churches and Dubai Data</h1><p>A free, open map of the {N} churches and congregations in Dubai that have a public source and meet at a licensed church site: {NB} church buildings in the Oud Metha and Jebel Ali church compounds and {NH} congregations that say they meet in them. Colours show Dubai's {NRES} residential communities by residents, growth, men per 100 women, and road distance to the nearest church site.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/singapore/">Singapore church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>
<div class="shell" id="shell">
<header class="topbar">
  <div class="brand"><h1 class="title">Dubai Churches and <em>Dubai Data</em> <span class="pv">Version 1.0</span></h1>
  <div class="byline">Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · 22 December 2026</div></div>
  <div class="uxhdr">
    <nav class="views" aria-label="View">
      <button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>
      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>
    </nav>
    <button type="button" class="uxcopy" id="uxcopy">Copy link</button>
  </div>
</header>
<div class="notice" role="note"><b>A sourced directory, not a census.</b> In Dubai, churches meet only on sites set aside by the government, so <span id="ntot"></span> churches are shown in two compounds: <span id="nd"></span> church buildings and <span id="ns"></span> congregations that meet in them. Over a hundred more congregations share these buildings and are not listed one by one. There are no religion figures for Dubai's communities.</div>

<div class="app" id="app">
  <aside class="side" id="side">
    <div class="uxtabs" role="group" aria-label="Side panel"><button class="uxtab" data-p="c" aria-pressed="true">Churches</button><button class="uxtab" data-p="w" aria-pressed="false">Areas</button><button class="uxtab" data-p="x" aria-pressed="false">Layers</button></div>

    <div class="pane" id="pane-c">
      <div class="pad">
        <h2 id="abouthead"></h2>
        <div class="fgrid" style="grid-template-columns:1fr 1fr"><div><label class="lbl" for="fd">Family</label><select id="fd"></select></div><div><label class="lbl" for="ft">Kind</label><select id="ft"><option value="">Any</option><option value="d">Church building</option><option value="s">Congregation meeting in one</option></select></div></div>
        <div class="fgrid">
          <div><label class="lbl" for="fb">Sector</label><select id="fb"></select></div>
          <div><label class="lbl" for="fl">Language</label><select id="fl"></select></div>
          <div><label class="lbl" for="fp">Placed</label><select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="compound">In its compound (approximate)</option><option value="none">Not placed</option></select></div>
        </div>
      </div>
      <div class="findbox"><input class="search" id="q" type="search" autocomplete="off" placeholder="Church, tradition or place" aria-label="Find a church"></div>
      <div class="listhead"><span class="count" id="count" role="status" aria-live="polite"></span>
        <button class="xbtn" id="xcopy" title="Copy the churches in this list to paste into a spreadsheet">Copy list</button><button class="xbtn" id="xcsv" title="Download the churches in this list as a CSV file">CSV</button>
        <select id="sort" aria-label="Sort list"><option value="n">Sort: name</option><option value="b">Sort: sector</option><option value="nt">Sort: community</option><option value="g">Sort: family</option></select>
        <span class="listkey">On each row: the church, its family and compound, and whether it is a church building or a congregation meeting in one. There is no ranking: attendance and accounts are not published.</span></div>
      <div class="list" id="list" role="list"></div>
    </div>

    <div class="pane" id="pane-w" hidden><div class="pad" style="overflow:auto">
      <h2>Dubai data: colour the communities</h2>
      <div class="fld"><label class="lbl" for="wm">Colour the {NRES} residential communities by</label><select id="wm"></select><div class="hint" id="wmnote"></div></div>
      <div class="fld"><label class="lbl" for="wm2">Compare with a second measure (optional)</label><select id="wm2"></select><div class="hint">Outlines the communities in the highest quarter on both measures, and shows how closely the two go together.</div></div>
      <div class="fld"><label class="lbl" for="wsch">Colour scale</label><select id="wsch"><option value="cb">Colour-blind friendly: dark red (highest) to pale yellow</option><option value="mono">One colour, light to dark</option></select></div>
      <div class="fld"><label class="lbl" for="wunit">Show figures for</label><select id="wunit"><option value="nta">{NCOMM} communities</option><option value="bor">{NSEC} sectors (residents-weighted)</option></select></div>
      <div class="fld"><label class="lbl" for="wpts">Church points</label><select id="wpts"><option value="auto">Automatic: shown when zoomed in</option><option value="all">Always show</option><option value="none">Hide church points</option></select></div>
      <div class="fld"><label class="lbl" for="wdot">Church dot style</label><select id="wdot"><option value="auto">Automatic: small dark dots when areas are coloured</option><option value="colour">Coloured by family</option><option value="dark">Small dark dots</option></select></div>
      <label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> communities that stay in the top fifth of the distance gap under every variant tried</span></label><div class="hint">Point at a community to see its name. Tap it for its numbers. Dubai has no small-area figures on religion, income or nationality, so the London Church Presence Gap Index cannot be built here. The distance gap has two parts with equal weight: residents, and road distance to the nearest church site. <a href="#" data-go="about">How the data is built</a></div>
    </div></div>

    <div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">
      <h2>Map layers</h2>
      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Community colours turn half see-through.</div></div>
      <label class="chk"><input type="checkbox" id="xbor" checked> Sector outlines</label>
      <label class="chk"><input type="checkbox" id="xlab" checked> Sector names (when zoomed in)</label>
      <label class="chk"><input type="checkbox" id="xnp"> Fade communities with few or no residents</label>
      <h2 style="margin-top:16px">Transport</h2>
      <label class="chk"><input type="checkbox" id="xsub"> Metro and tram lines</label>
      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All stations</option><option value="ada">Open Metro stations only</option></select></div>
      <div class="hint">Point at a station for its name. Metro stations: OpenStreetMap; stations away from the open Red and Green Lines are on the Blue Line, under construction. Oud Metha and Dubai Healthcare City stations are a short walk from the Oud Metha compound; the Jebel Ali compound is about 3 km from the nearest station.</div>
      <select id="xnh" hidden aria-hidden="true"><option value=""></option><option value="b"></option></select><select id="xsc" hidden aria-hidden="true"><option value=""></option><option value="c"></option><option value="k"></option><option value="m"></option><option value="e"></option><option value="p"></option><option value="y"></option></select>
    </div></div>
  </aside>

  <main class="main" id="mainmap">
    <div id="map" aria-label="Map of Dubai communities and churches"></div>
    <div class="zoomhint" id="zoomhint" hidden>Zoom in to see church points <button id="shownow">Show them now</button></div>
    <button type="button" class="sidetog" id="sidetog" aria-expanded="true">◀ Hide panel</button>
    <div class="wlegend" id="wlegend"></div>
    <div class="mapbtns"><button class="pill" id="blegend">Hide legend ▾</button><button class="pill" id="bpts"></button><button class="pill" id="bexp" title="Download the map as it is shown now, as a PNG image. The satellite photo is not included.">Export image</button></div>
    <div class="card" id="card" hidden tabindex="-1" role="region" aria-label="Details of the selected church or community"></div>
  </main>
</div>

<section class="view" id="view-find" hidden><div class="view-in" id="findIn"></div></section>
<section class="view" id="view-table" hidden><div class="view-in" style="max-width:1200px"><div class="tbar"><b id="tcount"></b><button class="xbtn" id="tcsv">CSV</button><span class="hint" style="margin:0">Search and filters from the map apply here too. Tap a column heading to sort, or a row to open the church.</span></div><div class="tscroll"><table id="tbl"></table></div></div></section>
<section class="view" id="view-about" hidden><div class="view-in" id="aboutIn"></div></section>
</div>
'''
