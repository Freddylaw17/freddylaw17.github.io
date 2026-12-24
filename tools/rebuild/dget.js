#!/usr/bin/env node
// Print a map page's data object D (const D={...}) as JSON. Usage: node dget.js <file>
const fs = require('fs');
const s = fs.readFileSync(process.argv[2], 'utf8'), i = s.indexOf('const D=');
let j = i + 8, d = 0, q = null;
for (; j < s.length; j++) {
  const c = s[j];
  if (q) { if (c === '\\') { j++; continue } if (c === q) q = null; continue }
  if (c === '"' || c === "'") q = c; else if (c === '{') d++; else if (c === '}') { d--; if (!d) break }
}
process.stdout.write(s.slice(i + 8, j + 1));
