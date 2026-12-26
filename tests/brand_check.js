// Brand check for churchmaps.org (ChurchMaps Marine 1.2, README "Brand").
// Counts, over every published HTML page, the things the brand guide asks for and the things it rules out,
// and compares each count with brand/baseline.json. A count may fall but never rise: the check fails if a
// change adds a page in the old style. Run with --update after a clean-up to lower the baseline.
//   node tests/brand_check.js            check against the baseline
//   node tests/brand_check.js --update   write the new (lower) counts to brand/baseline.json
//   node tests/brand_check.js --list KEY print the pages behind one count
// Target for every count: 0 (guide p.14 "Release the system in stages").
const fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..');
const CITY_TOOLS=/^(london|hk)[\\/](scripts|tests)$/; // London and Hong Kong keep their own build scripts and page fragments in their folders
const SKIP=new Set(['node_modules','build','.git','brand','tests','tools','.github']);
function walk(dir,out){for(const e of fs.readdirSync(dir,{withFileTypes:true})){
 if(e.name.startsWith('.')&&e.name!=='.well-known')continue;
 const p=path.join(dir,e.name);
 if(e.isDirectory()){if(!(dir===root&&SKIP.has(e.name))&&!CITY_TOOLS.test(path.relative(root,p)))walk(p,out)}
 else if(e.name.endsWith('.html'))out.push(path.relative(root,p))}return out}
const strip=h=>h.replace(/<script[\s\S]*?<\/script>/gi,' ').replace(/<style[\s\S]*?<\/style>/gi,' ').replace(/<[^>]+>/g,' ');
// Each rule: what the guide says, and a test that returns true when a page breaks it.
const RULES={
 no_brand_shell:{why:'every page carries the shared header and brand/brand.css (guide p.4, p.14)',
  test:(h)=>!(/<header class="(?:cm-site|site)"/.test(h)&&(/\/brand\/brand\.css|brand: Marine/.test(h)))},
 no_brand_fonts:{why:'Lora for titles, DM Sans for text (guide p.6)',test:(h)=>!/family=DM\+Sans/.test(h)},
 old_purple:{why:'Marine #1D426F is the action colour; the old purple #3B2A8C is retired (guide p.4-5)',test:(h)=>/#3b2a8c/i.test(h)},
 old_fonts:{why:'Bricolage Grotesque / Public Sans are not brand faces (guide p.6)',test:(h)=>/Bricolage|Public\+?\s?Sans/.test(h)},
 name_two_words:{why:'write ChurchMaps as one word with capital C and M (guide p.2)',test:(h)=>/Church Maps/.test(strip(h).replace(/\s+/g,' '))||/<title>[^<]*Church Maps/.test(h)},
 title_not_brand_suffix:{why:'page titles end "| ChurchMaps", e.g. "London church map | ChurchMaps" (guide p.13)',test:(h)=>{const t=(h.match(/<title>([^<]*)<\/title>/)||[])[1];return t!==undefined&&!/\| ChurchMaps\s*$/.test(t)}},
 heat_colours:{why:'shade data with the teal scale; never colour spiritual need (guide p.10)',test:(h)=>/#(800026|bd0026|e31a1c|fc4e2a)\b/i.test(h)},
 no_church_claim:{why:'never imply that no church exists: say "no listed church" (guide p.2)',test:(h)=>/\b[Nn]o church within\b/.test(h)},
 version_in_h1:{why:'keep version, source and licence together in the page details, not the title (guide p.12)',test:(h)=>/<h1[^>]*>(?:(?!<\/h1>)[\s\S])*Version/.test(h)},
 no_skip_link:{why:'provide a skip link (guide p.11)',test:(h)=>!/class="(?:cm-skip|skip|uxskip)"/.test(h)},
};
const args=process.argv.slice(2);
const files=walk(root,[]).sort();
const hits={};for(const k in RULES)hits[k]=[];
for(const f of files){const h=fs.readFileSync(path.join(root,f),'utf8');
 if(/<meta http-equiv="refresh"/i.test(h))continue; // redirect stubs
 for(const [k,r] of Object.entries(RULES))if(r.test(h))hits[k].push(f)}
const counts=Object.fromEntries(Object.entries(hits).map(([k,v])=>[k,v.length]));
if(args[0]==='--list'){console.log((hits[args[1]]||[]).join('\n'));process.exit(0)}
const basePath=path.join(root,'brand','baseline.json');
const base=fs.existsSync(basePath)?JSON.parse(fs.readFileSync(basePath,'utf8')):{};
const pages=files.length;
let fail=[],lower=[];
console.log(`Brand check: ${pages} pages`);
for(const [k,n] of Object.entries(counts)){const b=base.counts?base.counts[k]:undefined;
 const mark=b===undefined?'new':n>b?'WORSE':n<b?'better':'same';
 console.log(`${String(n).padStart(5)} ${k.padEnd(24)} baseline ${b===undefined?'-':String(b).padStart(5)}  ${mark}  ${RULES[k].why}`);
 if(b!==undefined&&n>b)fail.push(`${k}: ${n} pages, baseline ${b}. First new ones: ${hits[k].slice(0,5).join(', ')}`);
 if(b!==undefined&&n<b)lower.push(k)}
if(args[0]==='--update'){fs.writeFileSync(basePath,JSON.stringify({note:'Upper limits for tests/brand_check.js. Lower them with --update after a clean-up; never raise them by hand.',updated:new Date().toISOString().slice(0,10),pages,counts},null,1)+'\n');console.log('Baseline written: brand/baseline.json');process.exit(0)}
if(!base.counts){console.error('No brand/baseline.json. Run node tests/brand_check.js --update');process.exit(1)}
if(fail.length){console.error('Brand check failed (a count rose above its baseline):\n- '+fail.join('\n- '));process.exit(1)}
console.log(lower.length?`Brand check OK. Lower now: ${lower.join(', ')}. Run with --update to lock in the gain.`:'Brand check OK');
