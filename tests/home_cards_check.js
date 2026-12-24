// Checks the city cards on the churchmaps.org home page (index.html) follow the house rule
// set by Freddy on 22 Dec 2026: every card uses the London / New York layout, and the cards
// are ordered by churches per 10,000 residents, highest first. See README.md, "Home page cards".
// Run from the repository root: node tests/home_cards_check.js   (no browser needed)
const fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..');
const html=fs.readFileSync(path.join(ROOT,'index.html'),'utf8');
const errors=[];const fail=(card,msg)=>errors.push((card?card+': ':'')+msg);
const num=s=>Number(String(s).replace(/,/g,''));
const text=s=>s.replace(/<[^>]+>/g,'').replace(/\s+/g,' ').trim();

// Front page is English only (Freddy 22 Dec 2026): no Chinese, Japanese or Korean script.
const cjk=html.match(/[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\uf900-\ufaff]/);
if(cjk)fail('','non-English script on the home page: '+cjk[0]);

// the grid ends at <!-- /grid --> (since 24 Dec 2026 the world map and topics follow the cards), else at the old markers
const gridEnd=html.includes('<!-- /grid -->')?html.indexOf('<!-- /grid -->'):html.includes('<!-- cards:end -->')?html.indexOf('<!-- cards:end -->'):html.indexOf('<details id="counts">');
const grid=html.slice(html.indexOf('<div class="grid">'),gridEnd).replace(/<\/div>\s*$/,'');
const cards=grid.split(/(?=<a class="card)/).slice(1);
if(cards.length<2)fail('','fewer than two city cards found');
const rates=[];
for(const c of cards){
  const name=(c.match(/<h2>([\s\S]*?)<\/h2>/)||[])[1];
  const id=name?text(name):'(card without h2)';
  if(!name){fail(id,'missing <h2> city name');continue}
  if(!/^<a class="card" href="\/[a-z-]+\/(?:[a-z]{2}\/)?"/.test(c))fail(id,'card must be <a class="card" href="/city/"> (no "wide" or other variants), linking to the English main address');
  if(!/<\/div>\s*<\/div>\s*<\/a>\s*$/.test(c.trim()))fail(id,'card markup is not closed with </div></div></a>');
  // 1. Preview panel: a 1200 x 630 PNG drawn in the London style (tools/make_home_previews.js or the city's own tool),
  //    shown through <picture> with WebP copies and lazy loading (python3 tools/home_webp.py <city> writes both).
  const img=c.match(/<picture><source type="image\/webp" srcset="([^" ]+) 800w, ([^" ]+) 1200w" sizes="[^"]+"><img src="([^"?]+)(?:\?[^"]*)?" width="1200" height="630" alt="([^"]+)"( fetchpriority="high"| loading="lazy")? decoding="async"><\/picture>/);
  if(!img)fail(id,'needs <picture> with WebP sources around <img src="previews/<city>.png" width="1200" height="630" alt="...">: run python3 tools/home_webp.py <city>');
  else{
    const f=path.join(ROOT,img[3].replace(/^\//,''));
    if(!fs.existsSync(f))fail(id,'preview image not found: '+img[3]);
    else{const b=fs.readFileSync(f);if(b.readUInt32BE(16)!==1200||b.readUInt32BE(20)!==630)fail(id,'preview image is not 1200 x 630: '+img[3])}
    const base='/'+img[3].replace(/^\//,'').replace(/\.png$/,'');
    if(img[1]!==base+'-800.webp'||img[2]!==base+'.webp')fail(id,'WebP sources must be '+base+'-800.webp and '+base+'.webp');
    for(const w of [img[1],img[2]]){const wf=path.join(ROOT,w.replace(/^\//,''));
      if(!fs.existsSync(wf)||fs.readFileSync(wf).toString('latin1',8,12)!=='WEBP')fail(id,'WebP preview missing: '+w+' (run python3 tools/home_webp.py '+id.toLowerCase()+')');
      else if(fs.statSync(wf).mtimeMs+5e3<fs.statSync(f).mtimeMs&&!process.env.CI)fail(id,w+' is older than its PNG: run python3 tools/home_webp.py')}
    const n=cards.indexOf(c),want=n===0?' fetchpriority="high"':(n===1?undefined:' loading="lazy"');
    if(img[5]!==want)fail(id,'card '+(n+1)+' image must be '+(n===0?'fetchpriority="high"':n===1?'loaded at once (no loading attribute)':'loading="lazy"')+': run python3 tools/home_webp.py');
  }
  // 2. Name and listings
  if(!/<div class="city"><h2>[^<]+<\/h2><span class="count">[\d,]+ [a-z ]+<\/span><\/div>/.test(c))fail(id,'city line must be <h2>City</h2><span class="count">N listings</span>');
  // 3. Residents and source
  const pop=c.match(/<p class="pop">([\d,]+) residents · ([^<]+)<\/p>/);
  if(!pop)fail(id,'needs <p class="pop">N residents · source</p>');
  if(/<span class="count">[\d,]+ churches<\/span>/.test(c))fail(id,'card count must say "listings" (or "church buildings" on public-buildings-only maps), not "churches"');
  // 4. Rate block, worded as London's, with the basis count stated
  const rate=c.match(/<div class="rate"><strong>([\d.]+)<\/strong><span class="unit">churches per 10,000 residents<small(?: lang="en")?>Based on (?:all )?([\d,]+) ([^<]+)<\/small><\/span><\/div>/);
  if(!rate){fail(id,'rate block must read <strong>X</strong> "churches per 10,000 residents" <small>Based on N ...</small>');continue}
  // 5. Description and button
  if(!/<p class="desc">[^<]+<\/p>/.test(c))fail(id,'needs a one-line <p class="desc">');
  const go=c.match(/<span class="go">Open ([^<]+) map<\/span>/);
  if(!go)fail(id,'button must read "Open <City> map"');
  // Same calculation everywhere: basis count / residents on the card x 10,000,
  // two decimals (or two significant figures below 0.1).
  if(pop){
    const v=num(rate[2])/num(pop[1])*1e4;
    const want=v>=0.1?v.toFixed(2):v.toPrecision(2);
    if(rate[1]!==want)fail(id,`shows ${rate[1]} but ${rate[2]} / ${pop[1]} x 10,000 = ${want}`);
  }
  rates.push([id,Number(rate[1])]);
}
for(let i=1;i<rates.length;i++)if(rates[i][1]>rates[i-1][1])
  fail('','order: '+rates[i][0]+' ('+rates[i][1]+') must come before '+rates[i-1][0]+' ('+rates[i-1][1]+'); cards are ordered by churches per 10,000 residents, highest first');
if(!/<div class="summary"[^>]*><strong>Most churches per 10,000 residents first<\/strong>/.test(html))fail('','summary line must say "Most churches per 10,000 residents first"');
// No count of cities or maps anywhere on the page, including meta descriptions (Freddy 22 Dec 2026):
// new cities keep arriving, so a number goes stale. Lists of city names in descriptions are banned for the same reason.
const outsideCards=html.slice(0,html.indexOf('<div class="grid">'))+html.slice(html.includes('<!-- /grid -->')?gridEnd:html.indexOf('<details id="counts">'));
const counted=outsideCards.match(/\b(?:\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|[a-z]+ty(?:-[a-z]+)?)\s+(?:free\s+|open\s+|interactive\s+|church\s+)*(?:maps|cities|city maps|cards)\b/i);
if(counted)fail('','do not state how many cities or maps there are ("'+counted[0]+'")');
for(const m of html.matchAll(/(?:name="description"|property="og:description"|"description":)\s*(?:content=)?"([^"]*)"/g))
  if(/London.*(?:New York|Hong Kong)/.test(m[1]))fail('','descriptions must not list cities: "'+m[1].slice(0,60)+'..."');
// "Last updated" under the intro must not be older than the newest map in this repository.
{const m=html.match(/<p class="meta">Last updated <time datetime="(\d{4}-\d\d-\d\d)">/);
 if(!m)fail('','needs <p class="meta">Last updated <time datetime="YYYY-MM-DD">…</time> · licence · Privacy</p> under the intro');
 else{let newest='';for(const c of cards){const slug=(c.match(/href="\/([a-z0-9-]+)\//)||[])[1];const f=path.join(ROOT,slug||'-','index.html');
  if(fs.existsSync(f))for(const d of fs.readFileSync(f,'utf8').matchAll(/"dateModified":\s*"(\d{4}-\d\d-\d\d)/g))if(d[1]>newest)newest=d[1]}
  if(newest&&m[1]<newest)fail('','"Last updated" says '+m[1]+' but a map changed on '+newest+': update the date (datetime and words) in index.html')}}
if(!/<link rel="icon" href="\/favicon\.svg"/.test(html))fail('','favicon link missing from <head>');
if(errors.length){console.error('Home page card check failed:\n- '+errors.join('\n- '));process.exit(1)}
console.log('Home page cards OK: '+rates.map(r=>r[0]+' '+r[1]).join(' > '));
