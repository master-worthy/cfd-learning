#!/usr/bin/env node
// Data checks run by .github/workflows/checks.yml (front matter itself is validated by the Astro build).
// - every CSV under src/content/problems/**/data loads, with the same column count on every row
// - every problem folder has index.md; answer-key/solution front matter names an existing problem id
// - every download listed in front matter exists in public/files/<ID>/ (missing ones are reported; --strict fails)
// - every file in public/ is under 100 MB (warn at 50 MB)
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const strict = process.argv.includes('--strict');
let errors = 0, warnings = 0;
const err = (m) => { errors++; console.error('ERROR', m); };
const warn = (m) => { warnings++; console.warn('WARN ', m); };
const walk = (d) => fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]) : [];
const rel = (p) => path.relative(root, p);

const probRoot = path.join(root, 'src/content/problems');
const files = walk(probRoot);

for (const f of files.filter((f) => f.endsWith('.csv'))) {
  const lines = fs.readFileSync(f, 'utf8').split(/\r?\n/).filter((l) => l.trim() && !l.startsWith('#'));
  if (lines.length < 2) { err(`${rel(f)}: no data rows`); continue; }
  const n = lines[0].split(',').length;
  lines.forEach((l, i) => { const c = l.split(',').length; if (c !== n) err(`${rel(f)}:${i + 1}: ${c} columns, header has ${n}`); });
}

function frontMatter(f) {
  const m = fs.readFileSync(f, 'utf8').match(/^---\n([\s\S]*?)\n---/);
  return m ? m[1] : '';
}
const ids = new Map();
for (const f of files.filter((f) => f.endsWith(`${path.sep}index.md`))) {
  const fm = frontMatter(f);
  const id = (fm.match(/^id:\s*(\S+)/m) || [])[1];
  if (!id) { err(`${rel(f)}: no id`); continue; }
  ids.set(id, f);
  const downloads = [...fm.matchAll(/\{file:\s*([^,}]+)/g)].map((m) => m[1].trim());
  for (const d of downloads) {
    const p = path.join(root, 'public/files', id, d);
    if (!fs.existsSync(p)) (strict ? err : warn)(`${id}: download ${d} missing in public/files/${id}/`);
  }
}
for (const f of files.filter((f) => /(answer-key|solution)\.mdx$/.test(f) || /results[\\/].+\.ya?ml$/.test(f))) {
  const src = /\.ya?ml$/.test(f) ? fs.readFileSync(f, 'utf8') : frontMatter(f);
  const pid = (src.match(/^problem:\s*(\S+)/m) || [])[1];
  if (!pid) err(`${rel(f)}: no 'problem:' field`);
  else if (!ids.has(pid)) err(`${rel(f)}: problem ${pid} has no index.md`);
}
for (const f of walk(path.join(root, 'public'))) {
  const mb = fs.statSync(f).size / 1024 / 1024;
  if (mb > 100) err(`${rel(f)}: ${mb.toFixed(1)} MB, over GitHub's 100 MB limit (use Releases)`);
  else if (mb > 50) warn(`${rel(f)}: ${mb.toFixed(1)} MB, consider Releases`);
}
console.log(`check-data: ${ids.size} problem(s), ${errors} error(s), ${warnings} warning(s)`);
process.exit(errors ? 1 : 0);
