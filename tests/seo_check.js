// Search and AI visibility check for churchmaps.org (rules in README, "Search and AI visibility").
// Static: reads the files in this repository, no browser and no network. Run: node tests/seo_check.js
// Fails (exit 1) when a public map linked from the home page, or one of its language versions, breaks a rule.
const fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..'),SITE='https://churchmaps.org/';
const OTHER_REPOS=[];                          // London and Hong Kong moved into this repository on 26 Dec 2026
const UNLISTED=['ppt/'];           // must stay out of search
const AI_BOTS=['GPTBot','OAI-SearchBot','ChatGPT-User','ClaudeBot','Claude-SearchBot','PerplexityBot','Google-Extended','Applebot-Extended','CCBot'];
const rd=f=>fs.readFileSync(path.join(ROOT,f),'utf8'),ex=f=>fs.existsSync(path.join(ROOT,f));
const errs=[];const bad=(where,msg)=>errs.push(`${where}: ${msg}`);
const unesc=s=>s.replace(/&amp;/g,'&').replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>');
const head=h=>h.slice(0,Math.max(0,h.search(/<\/head>/i))||h.length);
const meta=(h,re)=>{const m=head(h).match(re);return m?unesc(m[1]):null};
// Chinese and Japanese have no spaces between words: count two CJK characters as one word.
const words=s=>{const t=s.replace(/<[^>]+>/g,' '),cjk=(t.match(/[\u3040-\u30ff\u3400-\u9fff]/g)||[]).length;return t.replace(/[\u3040-\u30ff\u3400-\u9fff]/g,' ').split(/\s+/).filter(Boolean).length+Math.round(cjk/2)};
// every typed object in the page's JSON-LD, nested ones included
function jsonld(h,where){const out=[];const walk=o=>{if(Array.isArray(o))return o.forEach(walk);if(o&&typeof o==='object'){if(o['@type'])out.push(o);Object.values(o).forEach(walk)}};
 for(const m of h.matchAll(/<script type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g)){
 try{walk(JSON.parse(m[1]))}catch(e){bad(where,'JSON-LD does not parse: '+e.message)}}return out}
const isType=(x,t)=>[].concat(x['@type']).includes(t);
const local=u=>u.startsWith(SITE)?u.slice(SITE.length):null;
const fileOf=p=>p===''||p.endsWith('/')?p+'index.html':p;

// --- site-wide files
const robots=rd('robots.txt'),sm=rd('sitemap.xml'),llms=rd('llms.txt');
if(!/User-agent: \*\s*\nAllow: \//.test(robots))bad('robots.txt','must allow every crawler (User-agent: * / Allow: /)');
if(/^Disallow:\s*\/\s*$/m.test(robots))bad('robots.txt','has a "Disallow: /" line');
for(const b of AI_BOTS)if(!robots.includes('User-agent: '+b))bad('robots.txt','does not name '+b);
if(!robots.includes('Sitemap: '+SITE+'sitemap.xml'))bad('robots.txt','no Sitemap line');
const locs=[...sm.matchAll(/<loc>([^<]+)<\/loc>(<lastmod>([^<]*)<\/lastmod>)?/g)].map(m=>({u:m[1],d:m[3]}));
const seen=new Set();for(const l of locs){if(seen.has(l.u))bad('sitemap.xml','listed twice: '+l.u);seen.add(l.u);
 const p=local(l.u);if(p==null){bad('sitemap.xml','not on churchmaps.org: '+l.u);continue}
 if(l.d&&!/^\d{4}-\d{2}-\d{2}$/.test(l.d))bad('sitemap.xml','lastmod not YYYY-MM-DD: '+l.u);
 if(!OTHER_REPOS.some(r=>p.startsWith(r))&&!ex(fileOf(p)))bad('sitemap.xml','no such page in this repository: '+l.u);
 if(UNLISTED.some(r=>p.startsWith(r)))bad('sitemap.xml','unlisted page must not be in the sitemap: '+l.u);
 if(ex(fileOf(p))&&fileOf(p).endsWith('.html')&&/<meta name="robots" content="[^"]*noindex/.test(rd(fileOf(p))))bad('sitemap.xml','page is noindex but in the sitemap: '+l.u)}
const inSm=u=>seen.has(u),lastmod=u=>(locs.find(l=>l.u===u)||{}).d;
for(const u of UNLISTED){if(llms.includes(SITE+u))bad('llms.txt','unlisted page must not be named: '+u);
 if(ex(u+'index.html')&&!/<meta name="robots" content="[^"]*noindex/.test(rd(u+'index.html')))bad(u,'unlisted page must carry meta robots noindex')}
if(!/^# /.test(llms))bad('llms.txt','must start with a "# " title line');
if(/\b(\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|twenty)\s+(cities|city maps|maps)\b/i.test((llms.match(/^> .*$/m)||[''])[0]))bad('llms.txt','the introduction states a number of cities or maps');

// --- every map on the home page, and its language versions
const home=rd('index.html');
const maps=[...new Set([...home.matchAll(/<a class="card" href="\/([a-z0-9-]+)\/"/g)].map(m=>m[1]))].filter(id=>ex(id+'/index.html'));
if(maps.length<3)bad('index.html','found fewer than 3 map links on the home page; has the card markup changed?');
const PRIV=[[/(?<![\d.])(?:\+44\s?7\d{3}|07\d{3})\s?\d{3}\s?\d{3}(?!\d)/,'a UK mobile number'],[/[\w.+-]+@(?:gmail|googlemail|hotmail|yahoo|outlook|live|icloud|me|aol|qq|163|126|naver|daum)\.[a-z.]+/i,'a personal e-mail address'],[/claude\.ai\//,'a claude.ai link']];
function privacy(f){const h=rd(f);for(const [re,what] of PRIV){const m=h.match(re);if(m)bad(f,`contains ${what} (${m[0]})`)}}

function checkPage(p,{map,generated}){
 const f=p+'index.html',h=rd(f),u=SITE+p,where=f;
 const lang=(h.match(/<html[^>]*\slang="([^"]+)"/)||[])[1];if(!lang)bad(where,'no <html lang>');
 const tr=/<title>([^<]*)<\/title>/,t=meta(h,tr)||(h.match(tr)||[])[1]; // a page whose scripts mention '</head>' before its title still has oneif(!t||t.length<15||t.length>100)bad(where,`title must be 15–100 characters (has ${t?t.length:0})`);
 const d=meta(h,/<meta name="description" content="([^"]*)"/);
 if(!d||[...d].length<50||[...d].length>160)bad(where,`meta description must be 50–160 characters (has ${d?[...d].length:0}); og:description can be longer`);
 if(meta(h,/<link rel="canonical" href="([^"]*)"/)!==u)bad(where,'canonical must be '+u);
 if(/<meta name="robots" content="[^"]*noindex/.test(head(h)))bad(where,'public page is noindex');
 const img=meta(h,/<meta property="og:image" content="([^"]*)"/);
 if(map){if(!img)bad(where,'no og:image');else if(local(img)==null||!ex(local(img)))bad(where,'og:image file missing: '+img);
  if(!/<meta name="twitter:card"/.test(h))bad(where,'no twitter:card')}
 if(!inSm(u))bad(where,'not in sitemap.xml');else if(!lastmod(u))bad(where,'no <lastmod> in sitemap.xml');
 // hreflang must be reciprocal and point at real pages
 const alts=[...head(h).matchAll(/<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"/g)].map(m=>({l:m[1],u:m[2]}));
 if(alts.length){if(!alts.some(a=>a.u===u))bad(where,'hreflang set does not include the page itself');
  for(const a of alts){const q=local(a.u.split('?')[0]);if(q==null||!ex(fileOf(q))){bad(where,'hreflang target missing: '+a.u);continue}
   if(a.u.includes('?'))continue; // a language chosen by query on the same page (Tokyo ?lang=ja)
   if(!rd(fileOf(q)).includes(`href="${u}"`))bad(where,'hreflang not returned by '+a.u)}}
 const ld=jsonld(h,where);
 if(map){const ds=ld.find(x=>isType(x,'Dataset'));
  if(!ds)bad(where,'no schema.org Dataset in JSON-LD');
  else{for(const k of ['name','description','license','creator'])if(!ds[k])bad(where,'Dataset has no '+k);
   if(ds.description&&(ds.description.length<50||ds.description.length>5000))bad(where,'Dataset description must be 50–5000 characters');
   const dist=[].concat(ds.distribution||[]);if(!dist.length)bad(where,'Dataset has no distribution (link the CSV / GeoJSON files)');
   for(const x of dist){const q=local(x.contentUrl||'');if(q==null||!ex(q))bad(where,'Dataset distribution file missing: '+x.contentUrl)}}
  const ns=(h.match(/<noscript>([\s\S]*?)<\/noscript>/)||[])[1]||'';
  if(words(ns)<40)bad(where,'needs a <noscript> summary of at least 40 words for readers without JavaScript');
  if(!llms.includes(u))bad(where,'not named in llms.txt')}
 if(generated){privacy(f);if(!ld.length)bad(where,'no JSON-LD');if(words(h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g,''))<150)bad(where,'fewer than 150 words of text')}
 return {h,ld,lang};
}

let pages=0;
for(const id of maps){
 const p0=id+'/',h0=rd(p0+'index.html');
 const vers=[p0,...[...head(h0).matchAll(/<link rel="alternate" hreflang="(?!x-default)[^"]+" href="https:\/\/churchmaps\.org\/([^"]+)"/g)].map(m=>m[1]).filter(q=>q!==p0&&!q.includes('?'))];
 const MARK='generated by tools/seo_pages.js';
 const template=h0.includes('id="findIn"')&&(!ex(p0+'facts/index.html')||rd(p0+'facts/index.html').includes(MARK));
 for(const p of vers){
  if(!ex(p+'index.html')){bad(p,'language version linked by hreflang does not exist');continue}
  const m=checkPage(p,{map:true});pages++;
  const ds=m.ld.find(x=>isType(x,'Dataset'))||{};
  // a key-facts page next to every map (hand-made ones are fine); template maps also get the church list
  if(p===p0||template){
   if(!ex(p+'facts/index.html')){bad(p,'no facts/ page: run node tools/seo_pages.js '+id);continue}
   const f=checkPage(p+'facts/',{generated:template});pages++;
   if(template){
    if(!f.ld.some(x=>isType(x,'FAQPage')))bad(p+'facts/','no FAQPage in JSON-LD');
    const fd=(f.ld.find(x=>isType(x,'Dataset'))||{}).dateModified;
    if(ds.dateModified&&fd!==ds.dateModified)bad(p+'facts/',`stale: made from the map dated ${fd}, the map is now ${ds.dateModified}. Run node tools/seo_pages.js ${id}`);
    if(!ex(p+'churches/index.html'))bad(p,'no churches/ page: run node tools/seo_pages.js '+id);
    else{checkPage(p+'churches/',{generated:true});pages++}
    if(!m.h.includes(`href="/${p}facts/"`))bad(p,'the map page does not link to its facts page (in <noscript>)');
   }
  }
 }
}
privacy('llms.txt');

if(errs.length){console.error(errs.map(e=>'✗ '+e).join('\n'));console.error(`\n${errs.length} problem(s). Rules: README.md, "Search and AI visibility".`);process.exit(1)}
console.log(`✓ search and AI visibility: ${maps.length} maps, ${pages} pages, robots.txt, sitemap.xml (${locs.length} URLs) and llms.txt all pass.`);
