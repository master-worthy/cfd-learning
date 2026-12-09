#!/usr/bin/env node
// Internal link checker for the built site: node tools/check-links.mjs dist [--base /cfd-learning]
// Every href/src that points inside the site must resolve to a file in dist/, and every #fragment
// on a page must match an id on the target page. External links are checked weekly, not here.
import fs from 'node:fs';
import path from 'node:path';

const dist = path.resolve(process.argv[2] || 'dist');
const bi = process.argv.indexOf('--base');
const base = (bi > 0 ? process.argv[bi + 1] : process.env.BASE_PATH || '/cfd-learning').replace(/\/$/, '');
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
const pages = walk(dist).filter((f) => f.endsWith('.html'));
const idCache = new Map();
const idsOf = (file) => {
  if (!idCache.has(file)) idCache.set(file, new Set([...fs.readFileSync(file, 'utf8').matchAll(/\sid="([^"]+)"/g)].map((m) => m[1])));
  return idCache.get(file);
};
function resolve(urlPath) {
  let p = decodeURIComponent(urlPath);
  if (!p.startsWith(base + '/') && p !== base) return null;
  p = p.slice(base.length) || '/';
  const cand = [path.join(dist, p), path.join(dist, p, 'index.html'), path.join(dist, p + '.html')];
  return cand.find((c) => fs.existsSync(c) && fs.statSync(c).isFile()) || null;
}
let bad = 0, checked = 0;
for (const page of pages) {
  const html = fs.readFileSync(page, 'utf8');
  const pageUrl = '/' + path.relative(dist, page).replace(/index\.html$/, '').split(path.sep).join('/');
  for (const m of html.matchAll(/\s(?:href|src)="([^"]+)"/g)) {
    const raw = m[1];
    if (/^(https?:|mailto:|data:|javascript:|\/\/)/.test(raw)) continue;
    checked++;
    const u = new URL(raw, 'http://x' + base + pageUrl);
    if (u.pathname.startsWith(base + '/pagefind/')) continue; // written by pagefind after the build
    const target = u.pathname === base + pageUrl && !raw.startsWith('/') && raw.startsWith('#') ? page : resolve(u.pathname);
    if (!target) { bad++; console.error(`BROKEN ${path.relative(dist, page)} -> ${raw}`); continue; }
    if (u.hash && target.endsWith('.html') && !idsOf(target).has(decodeURIComponent(u.hash.slice(1)))) {
      bad++; console.error(`BROKEN ANCHOR ${path.relative(dist, page)} -> ${raw}`);
    }
  }
}
console.log(`check-links: ${pages.length} pages, ${checked} internal links, ${bad} broken`);
process.exit(bad ? 1 : 0);
