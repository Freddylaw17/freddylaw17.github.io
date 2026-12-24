import json,sys,re,os,csv
sys.path.insert(0,'/tmp/pa/build')
from site_text import FA
R='/home/user/freddylaw17.github.io/'
S='/tmp/pa/site/'
D=json.load(open('/tmp/pa/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=N-ND;NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NB=len(D['boro'])
def build_body(lang):
    body=open(S+'body.html').read()
    def rep(old,new,cnt=1):
        nonlocal body
        n=body.count(old)
        if n!=cnt: sys.exit('body match %d: %s'%(n,old[:80]))
        body=body.replace(old,new)
    i=body.index('<noscript>');j=body.index('</noscript>')+11
    body=body[:i]+f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Paris Churches and Paris Data</h1><p>A free, open map of {N:,} churches with a public source in Paris and the inner ring (Hauts-de-Seine, Seine-Saint-Denis, Val-de-Marne): {ND:,} in the INSEE Sirene register of religious organisations and {NS} from OpenStreetMap only, across {NB} communes and Paris arrondissements and {NRES:,} IRIS neighbourhoods. Neighbourhood colours show residents, poverty, social housing, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/paris/fr/" hreflang="fr" lang="fr">Version française</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>'''+body[j:]
    body=re.sub(r'<h1 class="title">Singapore Churches and <em>Singapore Data</em>\s*<span class="pv">Version 1.1</span>','<h1 class="title">Paris Churches and <em>Paris Data</em> <span class="pv">Version 1.0</span>',body)
    rep('a sourced directory with stated gaps · 22 December 2026</div>','Paris and the inner ring · a sourced directory with stated gaps · 22 December 2026 · <a href="/paris/fr/" hreflang="fr" lang="fr">Français</a></div>')
    i=body.index('<div class="notice" role="note">');j=body.index('</div>',i)+6
    body=body[:i]+'<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> in the INSEE Sirene register of religious organisations and <span id="ns"></span> from OpenStreetMap only. Many churches meet in rented halls, shops and offices under another name. Few dots in an area means "not collected", not "no church". France\u2019s census has no religion question, so no religion figures are shown.</div>'+body[j:]
    rep('<option value="d">Charity register</option><option value="s">OpenStreetMap only</option>','<option value="d">Sirene register</option><option value="s">OpenStreetMap only</option>')
    rep('<label class="lbl" for="fb">Planning area</label>','<label class="lbl" for="fb">Commune</label>')
    i=body.index('<select id="fp">');j=body.index('</select>',i)+9
    body=body[:i]+'<select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At the register address</option><option value="area">Neighbourhood centre (home address)</option></select>'+body[j:]
    rep('<option value="b">Sort: planning area</option><option value="nt">Sort: subzone</option>','<option value="b">Sort: commune</option><option value="nt">Sort: neighbourhood</option>')
    i=body.index('<span class="listkey">');j=body.index('</span>',i)+7
    body=body[:i]+'<span class="listkey">On each row: the church, its family and neighbourhood, and the evidence for it (the Sirene register, or OpenStreetMap only). There is no ranking: attendance and accounts are not published.</span>'+body[j:]
    rep('<h2>Singapore data: colour the subzones</h2>','<h2>Paris data: colour the neighbourhoods</h2>')
    rep('<label class="lbl" for="wm">Colour the 241 residential subzones by</label>',f'<label class="lbl" for="wm">Colour the {NRES:,} residential neighbourhoods by</label>')
    rep('<div class="hint">Outlines the subzones in the highest quarter on both measures, and shows how closely the two go together.</div>','<div class="hint">Outlines the neighbourhoods in the highest quarter on both measures, and shows how closely the two go together.</div>')
    rep('<option value="nta">332 subzones</option><option value="bor">55 planning areas (residents-weighted)</option>',f'<option value="nta">{len(D["nta"]["features"]):,} neighbourhoods (IRIS)</option><option value="bor">{NB} communes and arrondissements (residents-weighted)</option>')
    i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
    body=body[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> neighbourhoods that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a neighbourhood to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with three parts of equal weight (poverty, residents per church within a 15-minute walk, growth); France counts no religion, so the London \u201cnot Christian\u201d part is left out. <a href="#" data-go="about">How the data is built</a></div>'+body[j:]
    i=body.index('<div class="pane" id="pane-x" hidden>');j=body.index('</aside>',i)
    body=body[:i]+'''<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">
      <h2>Map layers</h2>
      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Neighbourhood colours turn half see-through.</div></div>
      <label class="chk"><input type="checkbox" id="xbor" checked> Commune and arrondissement outlines</label>
      <label class="chk"><input type="checkbox" id="xlab" checked> Commune names (when zoomed in)</label>
      <label class="chk"><input type="checkbox" id="xnp"> Fade neighbourhoods with few or no residents</label>
      <h2 style="margin-top:16px">Transport</h2>
      <label class="chk"><input type="checkbox" id="xsub"> Métro, RER, tram and train lines</label>
      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All stations</option><option value="ada">Métro and RER only</option></select></div>
      <h2 style="margin-top:16px">Growth</h2>
      <div class="fld"><label class="lbl" for="xnh">New stations</label><select id="xnh"><option value="">Hide new stations</option><option value="b">New stations, works under way</option></select></div>
      <div hidden><select id="xsc"><option value="">-</option><option value="c">-</option><option value="k">-</option><option value="m">-</option><option value="e">-</option><option value="p">-</option><option value="y">-</option></select></div>
      <div class="hint">Point at a station for its name. New stations (mostly the Grand Paris Express): point at one for the number of churches on this map within 500 m. Sources: Île-de-France Mobilités (lines and stations); Région Île-de-France (stations in project, status “works”).</div>
    </div></div>
  '''+body[j:]
    rep('aria-label="Map of Singapore subzones and churches"','aria-label="Map of Paris neighbourhoods and churches"')
    rep('aria-label="Details of the selected church or subzone"','aria-label="Details of the selected church or neighbourhood"')
    for bad in ['Singapore','subzone','planning area','HDB','charity','Charity']:
        assert bad not in body,(bad,body[body.index(bad)-80:body.index(bad)+40])
    return body
if __name__=='__main__':
    lang=sys.argv[1] if len(sys.argv)>1 else 'en'
    b=build_body('en'); open(S+'body_en.html','w').write(b); print('body ok',len(b))
