#!/usr/bin/env node
// Every map on the home page lists Christian congregations only, and only the
// groups its README entry keeps (Jehovah's Witnesses, Latter-day Saints,
// Christian Science, Unitarian, Unity, Swedenborgian New Church, Iglesia ni
// Cristo and similar groups are left out). This check reads the church list
// embedded in each map (D.cong, or D.cc in São Paulo) and fails when a name
// carries a word that marks another faith, an excluded group or a place that
// is not a congregation, unless that exact name is in ALLOW below with the
// reason it is a church after all.
//
// Found a real church that trips the check? Add it to ALLOW with a reason.
// Found a non-church? Take it off with tools/remove_churches.py.
// Five-city audit and whole-site scan, 24 Dec 2026: 80 listings removed.
// Lagos/Manila recheck, 24 Dec 2026: Iglesia ni Cristo "locale congregation"
// listings, youth churches (MFM "YC"), a men's ministry and a basketball court.
//
// It also fails when any page or download links to a website domain listed in
// tools/bad_websites.tsv (church domains that lapsed and now show a casino,
// betting site or domain-for-sale page). Clear such links with
// tools/clear_websites.py. Monthly reports in audits/links/ (tools/link_check.py) are not scanned.
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.join(__dirname, '..');

const DENY = new RegExp('\\b(' + [
  'gurdwara', 'gurudwara', 'sikh', 'singh sabha', 'mandir', 'hindu', 'ganesh', 'krishna', 'iskcon', 'shiva', 'durga',
  'swami', 'ashram', 'vedanta', 'sai baba', 'venkateswara', 'sai temple', 'shri ram', 'radha',
  'buddh', 'budis', 'vihara', 'zen cent', 'zen centre', 'zen center', 'dharma', 'won bul', 'maitreya',
  'mosque', 'masjid', 'mesquita', 'mezquita', 'islamic', 'muslim',
  'synagogue of', 'jewish community', 'chabad',
  'kingdom hall', 'sal[oó]n del reino', 'sal[aã]o do reino', "jehovah'?s witness", 'testemunhas de jeov', 'testigos de jehov',
  'latter-day', 'latter day saints', 'lds', 'mormon', 'sud', 's\\.u\\.d', 'santos dos [úu]ltimos', 'santos de los [úu]ltimos',
  'christian science', 'church of christ,? scientist', 'christian scientist', 'scientolog', 'cienciolog',
  'unitarian', 'swedenborg', 'iglesia ni cristo', 'iglesianicristo', 'locale congregation',
  'youthchurch', 'mfm( [a-z]+)? yc', 'covered court', 'senior minister of',
  'spiritist', 'espiritis', 'esp[ií]rita', 'kardec', 'umbanda', 'candombl', 'ogum', 'orix[aá]',
  'rosicruc', 'eckankar', 'theosoph', 'free ?mason', 'masonic', 'grand lodge', 'illuminati', 'magick', 'wicca', 'pagan',
  "baha'?i", 'bahá', 'confucian', 'tao', 'taoist', 'daoist', 'shinto', 'tenrikyo', 'soka gakkai', 'seicho',
  'messi[aâ]nica', 'yogoda', 'yoga', 'meditation cent', 'gym',
  'temple saints', 'brazil temple', 'colombia temple', 'templo de bogot',
  // all-city screen, 24 Dec 2026 (tools/screen_listings.py and the 20-per-city sample)
  'christ scien\\w*', 'grande loge', 'loge ma[cç]onn\\w*', 'massonica', 'messianca', 'xamanismo', 'shaman\\w*', 'reiyukai',
  'dootoku', 'cabocla', 'solo sagrado', 'consci[eê]ncia suprema', 'sagrada flor de l[oó]tus', 'serpente sagrada', 'recanto sagrado',
  'odontolog\\w*', 'dentista', 'lanchonete', 'restaurante', 'pet shop', 'veterin[aá]ria', 'imobili[aá]rios?', 'padaria', 'farm[aá]cia',
  'mercado', 'estacionamento', 'grill', 'hostel', 'secretariado', 'pintura de imagens', 'pastoral da crian[cç]a',
  // one definition of a church, 24 Dec 2026 (tools/inclusion.json "excluded")
  'testigos de geova', 'united pentecostal church', 'christadelph\\w*', 'unification church', 'family federation for world peace',
  'shincheonji', '신천지', 'world mission society', 'ahnsahnghong', '안상홍',
].join('|') + ')\\b', 'i');

// city|exact name -> why it stays (checked 24 Dec 2026 unless stated)
const ALLOW = {
  'auckland|Masonic Hall': 'Presbyterian congregation (Charities Register) that meets in a Masonic hall',
  'mexico-city|Iglesia Cristiana Lds Lenguaje de Salvación': '"LDS" here is the church\'s own initials, an evangelical church',
  'lima|Capilla Ñaña Sud': 'Catholic chapel on the Diocese of Chosica list; "Sud" is part of the place name',
  'buenos-aires|Iglesia Bautista Flores Sud': 'Baptist church; Flores Sud is a neighbourhood',
  'buenos-aires|Iglesia Cristiana Evangélica (Dock Sud (tract 7))': 'Dock Sud is a place',
  'buenos-aires|Parroquia Sagrado Corazón de Jesús (Dock Sud (tract 9))': 'Catholic parish; Dock Sud is a place',
  'johannesburg|Community Pentecostal Church in SOUTH Africa ( La 30e CPCO Afrique DU SUD': 'French "du Sud" = of the South',
  'paris|Église Adventiste du 7e jour Paris-Sud': 'Adventist church; Paris-Sud is a place',
  'paris|Église Protestante Chinois du Sud': 'Chinese Protestant church; "du Sud" = southern',
  'sao-paulo|Igreja Sao Joao Batista e Estacionamento': 'Catholic church; the census entry also names its car park',
  'sao-paulo|Igreja Evangelica Familia Restaurante': 'evangelical church ("Família Restaurada", restored family), census spelling',
};

// Known non-churches that cannot be taken off with tools/remove_churches.py
// because the map's pages are built by hand or by a builder kept outside this
// repository. Each must go at that map's next rebuild; the check names them
// on every run so they are not forgotten.
const PENDING = {
  'nyc|Most Worshipful Hiram Grand Lodge Fraternal': 'Masonic lodge; NYC borough, family and neighbourhood pages are hand-built (found 24 Dec 2026)',
};

function loadD(city) {
  const f = fs.existsSync(path.join(ROOT, city, 'd.js')) ? path.join(ROOT, city, 'd.js') : path.join(ROOT, city, 'index.html');
  const t = fs.readFileSync(f, 'utf8');
  const i = t.search(/(?:const|let|var)\s+D\s*=\s*\{/);
  if (i < 0) return null;
  const j = t.indexOf('{', i); let d = 0, k = j, s = null;
  for (; k < t.length; k++) {
    const c = t[k];
    if (s) { if (c === '\\') { k++; continue } if (c === s) s = null; continue }
    if (c === '"' || c === "'") { s = c; continue }
    if (c === '{') d++; else if (c === '}') { d--; if (!d) break }
  }
  return vm.runInNewContext('(' + t.slice(j, k + 1) + ')');
}

const home = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const cities = [...home.matchAll(/<a class="card" href="\/([a-z0-9-]+)\/"/g)].map(m => m[1]);
let checked = 0, names = 0; const bad = [], used = new Set();
for (const city of cities) {
  if (!fs.existsSync(path.join(ROOT, city, 'index.html'))) continue; // served from another repository
  const D = loadD(city);
  if (!D) continue;
  const list = D.cong ? D.cong.map(x => x.n) : D.cc ? D.cc.map(r => r[0]) : null;
  if (!list) continue;
  checked++; names += list.length;
  for (const n of list) {
    if (!DENY.test(n)) continue;
    const key = city + '|' + n;
    if (ALLOW[key]) { used.add(key); continue }
    if (PENDING[key]) { console.log('pending removal at next rebuild: ' + key + ' (' + PENDING[key] + ')'); continue }
    bad.push(key);
  }
}
for (const k of Object.keys(ALLOW)) if (!used.has(k)) console.log('note: ALLOW entry no longer needed: ' + k);
// Lapsed church domains: no page or download may link to them.
const BAD_HOSTS = fs.readFileSync(path.join(ROOT, 'tools', 'bad_websites.tsv'), 'utf8').split('\n')
  .filter(l => l.trim() && !l.startsWith('#')).map(l => l.split('\t')[0].trim().toLowerCase());
const hostOf = u => u.replace(/^[a-z]+:\/\//i, '').split(/[\/?#:]/)[0].toLowerCase().replace(/^www\./, '');
// An email address typed into the website field ("name2030agmail.com", "church.gmail.com") is a
// private contact, not a website: never publish one.
const MAILHOST = /(?:g(?:oogle)?mail|yahoo|hotmail|outlook|icloud)(?:\.|com$)/;
const isBad = u => { const h = hostOf(u); return MAILHOST.test(h) || BAD_HOSTS.some(b => h === b || h.endsWith('.' + b)) };
const badLinks = [];
let filesScanned = 0;
const walk = dir => {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name.startsWith('.') || e.name === 'node_modules' || e.name === 'tools' || e.name === 'tests') continue;
    const f = path.join(dir, e.name);
    if (path.relative(ROOT, f) === path.join('audits', 'links')) continue;  // monthly link reports list lapsed hosts on purpose
    if (e.isDirectory()) { walk(f); continue }
    if (!/\.(html|js|csv|geojson|json|txt)$/.test(e.name)) continue;
    const t = fs.readFileSync(f, 'utf8'); filesScanned++;
    for (const m of t.matchAll(/(?:https?:\/\/|\bwww\.)[^\s"'<>,;)\\]+/gi)) if (isBad(m[0])) badLinks.push(path.relative(ROOT, f) + ': ' + m[0]);
  }
};
walk(ROOT);
if (badLinks.length) {
  console.error('Links to church website domains that now show a casino, betting site or domain sale (tools/bad_websites.tsv):');
  for (const b of badLinks.slice(0, 50)) console.error('  ' + b);
  console.error('Clear them with python3 tools/clear_websites.py.');
  process.exit(1);
}
console.log(`denylist_check: ${filesScanned.toLocaleString('en')} files hold no link to the ${BAD_HOSTS.length} lapsed church domains`);
if (checked < 40) { console.error(`denylist_check: only ${checked} maps read; the data format may have changed`); process.exit(1) }
if (bad.length) {
  console.error('Listings whose name marks another faith, an excluded group or a non-congregation:');
  for (const b of [...new Set(bad)]) console.error('  ' + b);
  console.error('Remove them with tools/remove_churches.py, or add the exact name to ALLOW in tests/denylist_check.js with the reason it is a church.');
  process.exit(1);
}
console.log(`denylist_check: ${checked} maps, ${names.toLocaleString('en')} listings, none flagged`);
