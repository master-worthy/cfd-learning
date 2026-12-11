#!/usr/bin/env node
// Print the question sheets (dist/print/<id>/) and level booklets (dist/print/level/<key>/) to PDF in
// dist/files/pdf/ with headless Chrome. Question content only: answer keys and solutions stay on the site.
// Runs after `astro build`. Chrome: $CHROME_PATH, or the usual install locations. Without Chrome it warns
// and exits 0, so a local build still works (the PDF links then point at files that were not made).
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';

const dist = path.resolve(process.argv[2] || 'dist');
const base = (process.env.BASE_PATH ?? '/cfd-learning').replace(/\/$/, '');
const candidates = [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', 'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].filter(Boolean);
const chrome = candidates.find((c) => fs.existsSync(c));
let puppeteer;
try { puppeteer = (await import('puppeteer-core')).default; } catch { /* not installed */ }
if (!chrome || !puppeteer) { console.warn('make-pdfs: skipped (no Chrome or puppeteer-core found; set CHROME_PATH)'); process.exit(0); }

const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf' };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (!p.startsWith(base + '/')) { res.writeHead(404); return res.end(); }
  p = path.join(dist, p.slice(base.length));
  if (fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, 'index.html');
  if (!fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const origin = `http://127.0.0.1:${server.address().port}${base}`;
// Links inside the PDFs must point at the public site, not at this local server.
const pub = (process.env.SITE_URL || 'https://master-worthy.github.io').replace(/\/$/, '') + base;

const jobs = [];
const printDir = path.join(dist, 'print');
for (const d of fs.readdirSync(printDir)) {
  const m = d.match(/^level-(.+)$/);
  jobs.push([`/print/${d}/`, m ? `CFD-Learning-Level-${m[1].toUpperCase()}.pdf` : `${d.toUpperCase()}.pdf`]);
}
const out = path.join(dist, 'files', 'pdf');
fs.mkdirSync(out, { recursive: true });

const browser = await puppeteer.launch({ executablePath: chrome, args: ['--no-sandbox', '--font-render-hinting=none'] });
const page = await browser.newPage();
const footer = `<div style="width:100%;font:7.5pt Inter,Arial,sans-serif;color:#7a8597;padding:0 15mm;display:flex;justify-content:space-between"><span>CFD Learning · MWI · Master Worthy Initiatives</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`;
for (const [route, file] of jobs) {
  await page.goto(origin + route, { waitUntil: 'networkidle0', timeout: 60000 });
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate((from, to) => document.querySelectorAll('a[href]').forEach((a) => { if (a.href.startsWith(from)) a.href = to + a.href.slice(from.length); }), origin, pub);
  await page.pdf({ path: path.join(out, file), format: 'A4', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: footer });
  console.log(`make-pdfs: ${file} (${(fs.statSync(path.join(out, file)).size / 1024).toFixed(0)} KB)`);
}
await browser.close();
server.close();
console.log(`make-pdfs: ${jobs.length} PDFs in ${path.relative(process.cwd(), out)}`);
