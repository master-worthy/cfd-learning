// Small progressive enhancements. Every page still reads without JavaScript.
import { load, setSoftware, setTrack, setDone, doneIds } from './progress';

function copyText(text: string, btn: HTMLElement) {
  navigator.clipboard?.writeText(text).then(() => { const t = btn.textContent; btn.textContent = 'Copied'; setTimeout(() => (btn.textContent = t), 1200); });
}

// Copy buttons on code blocks
document.querySelectorAll<HTMLPreElement>('pre').forEach((pre) => {
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'copy-btn'; b.textContent = 'Copy'; b.setAttribute('aria-label', 'Copy code');
  b.addEventListener('click', () => copyText(pre.querySelector('code')?.innerText ?? pre.innerText, b));
  pre.appendChild(b);
});
// Copy buttons on menu paths
document.querySelectorAll<HTMLElement>('.menupath[data-path]').forEach((m) => {
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'copy-btn'; b.textContent = 'Copy'; b.setAttribute('aria-label', 'Copy menu path');
  b.addEventListener('click', () => copyText(m.dataset.path || '', b));
  m.appendChild(b);
});
// Permalinks on headings
document.querySelectorAll<HTMLElement>('.prose h2[id], .prose h3[id]').forEach((h) => {
  const a = document.createElement('a');
  a.href = '#' + h.id; a.className = 'heading-link'; a.textContent = '#'; a.setAttribute('aria-label', 'Link to this section');
  h.appendChild(a);
});

// Scroll spy for the table of contents and the step strip
const spyLinks = Array.from(document.querySelectorAll<HTMLAnchorElement>('.toc a[href^="#"], .stepstrip a[href^="#"]'));
if (spyLinks.length && 'IntersectionObserver' in window) {
  const byId = new Map<string, HTMLAnchorElement[]>();
  spyLinks.forEach((a) => { const id = decodeURIComponent(a.hash.slice(1)); byId.set(id, [...(byId.get(id) || []), a]); });
  const visible = new Set<string>();
  const obs = new IntersectionObserver((entries) => {
    entries.forEach((e) => (e.isIntersecting ? visible.add(e.target.id) : visible.delete(e.target.id)));
    const first = Array.from(byId.keys()).find((id) => visible.has(id));
    if (!first) return;
    spyLinks.forEach((a) => a.classList.remove('active'));
    // highlight the matching TOC link, and the step-strip chip whose step contains it
    byId.get(first)?.forEach((a) => a.classList.add('active'));
  }, { rootMargin: '-80px 0px -65% 0px' });
  byId.forEach((_, id) => { const el = document.getElementById(id); if (el) obs.observe(el); });
}

// Software tabs, synced site-wide (choosing Foundation once shows Foundation everywhere)
function showSoftware(sw: string) {
  document.querySelectorAll<HTMLElement>('.sw-tabs').forEach((group) => {
    const btns = group.querySelectorAll<HTMLButtonElement>('[role="tab"]');
    const has = Array.from(btns).some((b) => b.dataset.sw === sw);
    if (!has) return;
    btns.forEach((b) => b.setAttribute('aria-selected', String(b.dataset.sw === sw)));
    group.querySelectorAll<HTMLElement>('[role="tabpanel"]').forEach((p) => (p.hidden = p.dataset.sw !== sw));
  });
}
document.querySelectorAll<HTMLElement>('.sw-tabs').forEach((group) => {
  group.querySelectorAll<HTMLButtonElement>('[role="tab"]').forEach((b) => b.addEventListener('click', () => {
    showSoftware(b.dataset.sw || ''); setSoftware(b.dataset.sw || '');
  }));
});
const savedSw = load().software;
if (savedSw) showSoftware(savedSw);

// Track picker: highlight matching downloads, remember per problem
document.querySelectorAll<HTMLElement>('.trackpicker').forEach((tp) => {
  const id = tp.dataset.problem || '';
  const table = document.querySelector<HTMLElement>('.downloads');
  const note = document.querySelector<HTMLElement>('.track-note');
  const notes = JSON.parse(tp.dataset.notes || '{}');
  const apply = (t: string) => {
    tp.querySelectorAll<HTMLButtonElement>('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.track === t)));
    table?.querySelectorAll<HTMLTableRowElement>('tbody tr').forEach((tr) => {
      const tracks = (tr.dataset.tracks || '').split(',');
      const on = !t || tracks.includes(t) || tracks.includes('all');
      tr.classList.toggle('dim', !on); tr.classList.toggle('hl', !!t && on);
    });
    if (note) note.textContent = notes[t] || '';
  };
  tp.querySelectorAll<HTMLButtonElement>('button').forEach((b) => b.addEventListener('click', () => { apply(b.dataset.track || ''); setTrack(id, b.dataset.track || ''); }));
  const saved = load().tracks[id];
  if (saved) apply(saved);
});

// Mark as done
document.querySelectorAll<HTMLElement>('.markdone').forEach((m) => {
  const id = m.dataset.problem || '';
  const btn = m.querySelector<HTMLButtonElement>('button');
  const render = () => {
    const done = !!load().problems[id]?.done;
    if (btn) { btn.textContent = done ? 'Completed ✓' : 'Mark as done'; btn.className = 'btn btn-small ' + (done ? 'btn-primary' : 'btn-ghost'); btn.setAttribute('aria-pressed', String(done)); }
  };
  btn?.addEventListener('click', () => {
    const done = !load().problems[id]?.done;
    setDone(id, done, done ? { track: load().tracks[id] } : {});
    render();
  });
  render();
});

// Ticks in sidebars, accordions and level meters
function paintProgress() {
  const done = new Set(doneIds());
  document.querySelectorAll<HTMLElement>('[data-tick]').forEach((el) => el.classList.toggle('done', done.has(el.dataset.tick || '')));
  document.querySelectorAll<HTMLElement>('[data-progress-of]').forEach((el) => {
    const ids = (el.dataset.progressOf || '').split(',').filter(Boolean);
    const n = ids.filter((i) => done.has(i)).length;
    const label = el.querySelector<HTMLElement>('[data-progress-label]');
    const bar = el.querySelector<HTMLElement>('.meter span');
    if (label) label.textContent = `${n} of ${ids.length}`;
    if (bar) bar.style.width = ids.length ? `${(100 * n) / ids.length}%` : '0';
  });
}
paintProgress();
window.addEventListener('cfdl:progress', paintProgress);

// Sidebar drawer on small screens (course content / section pages)
document.querySelectorAll<HTMLButtonElement>('.side-toggle').forEach((b) => {
  b.addEventListener('click', () => {
    const nav = b.closest('.sidebar');
    const open = !nav?.classList.contains('open');
    nav?.classList.toggle('open', open);
    b.setAttribute('aria-expanded', String(open));
  });
});

// Verification badges: open on wide screens, folded to a one-line summary on phones
const wide = matchMedia('(min-width: 861px)');
const syncVerify = () => document.querySelectorAll<HTMLDetailsElement>('details[data-open-wide]').forEach((d) => (d.open = wide.matches));
syncVerify();
wide.addEventListener('change', syncVerify);

// Back to top
const topBtn = document.createElement('button');
topBtn.type = 'button';
topBtn.className = 'to-top no-print';
topBtn.setAttribute('aria-label', 'Back to top');
topBtn.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="m6 15 6-6 6 6" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round"/></svg>';
topBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
document.body.append(topBtn);
const onScroll = () => topBtn.classList.toggle('show', window.scrollY > 900);
window.addEventListener('scroll', onScroll, { passive: true });
onScroll();

// Scroll state for the top bar (glass over the home hero, solid after scrolling) and reading progress
const bar = document.querySelector<HTMLElement>('.read-progress span');
const topbar = document.querySelector<HTMLElement>('.topbar');
const onScroll2 = () => {
  const y = window.scrollY;
  topbar?.classList.toggle('scrolled', y > 24);
  if (bar) {
    const h = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.transform = `scaleX(${h > 0 ? Math.min(1, y / h) : 0})`;
  }
};
window.addEventListener('scroll', onScroll2, { passive: true });
onScroll2();

// Reveal on scroll
const revealEls = document.querySelectorAll<HTMLElement>('.reveal');
if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  document.documentElement.classList.add('js-reveal');
  const io = new IntersectionObserver((entries) => entries.forEach((e) => { if (e.isIntersecting) { (e.target as HTMLElement).classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  revealEls.forEach((el, i) => { el.style.transitionDelay = `${(i % 6) * 60}ms`; io.observe(el); });
}

// Ctrl/Cmd + K focuses search
document.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    const input = document.querySelector<HTMLInputElement>('.pagefind-ui__search-input');
    if (input) { e.preventDefault(); document.querySelector('.topbar')?.classList.add('open'); input.focus(); }
  }
});

// ---------- Problem workspace ----------
const main = document.querySelector<HTMLElement>('.course-main');
const typing = (e: Event) => { const t = e.target as HTMLElement; return !!t.closest('input, textarea, select, [contenteditable]'); };

// Step headings (F1 · ..., O3 · ...) get a step badge
const stepHeads: HTMLElement[] = [];
main?.querySelectorAll<HTMLElement>('h2[id], h3[id]').forEach((h) => {
  const tn = Array.from(h.childNodes).find((n) => n.nodeType === 3 && n.textContent?.trim());
  const m = tn?.textContent?.match(/^\s*([FO]\d{1,2})\s*·\s*/);
  if (!tn || !m) return;
  tn.textContent = tn.textContent!.slice(m[0].length);
  const b = document.createElement('span');
  b.className = `step-badge ${m[1][0] === 'F' ? 'sb-f' : 'sb-o'}`;
  b.textContent = m[1];
  h.prepend(b);
  h.classList.add('step-head');
  stepHeads.push(h);
});

// Step strip: tooltips with the step title, chips already passed are filled
const chips = Array.from(document.querySelectorAll<HTMLAnchorElement>('.stepstrip a[href^="#"]'));
chips.forEach((a) => { const t = document.getElementById(decodeURIComponent(a.hash.slice(1))); if (t) a.title = t.textContent?.trim() || ''; });
if (chips.length) {
  const mark = () => chips.forEach((a) => { const t = document.getElementById(decodeURIComponent(a.hash.slice(1))); a.classList.toggle('passed', !!t && t.getBoundingClientRect().top < 120); });
  window.addEventListener('scroll', mark, { passive: true }); mark();
}

// Focus mode: hide both sidebars and widen the reading column (remembered, key F)
if (main && document.querySelector('.course') && main.querySelector('.tabs')) {
  const KEY = 'cfdl-focus';
  const setFocus = (on: boolean) => { document.documentElement.classList.toggle('focus', on); try { localStorage.setItem(KEY, on ? '1' : ''); } catch {} fb.setAttribute('aria-pressed', String(on)); fb.querySelector('span')!.textContent = on ? 'Exit focus' : 'Focus'; };
  const fb = document.createElement('button');
  fb.type = 'button'; fb.className = 'focus-btn no-print'; fb.title = 'Focus mode (F)';
  fb.innerHTML = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></svg><span>Focus</span>';
  fb.addEventListener('click', () => setFocus(!document.documentElement.classList.contains('focus')));
  const tabs = main.querySelector('.tabs');
  if (tabs) { const row = document.createElement('div'); row.className = 'tabs-row'; tabs.before(row); row.append(tabs, fb); }
  let saved = false; try { saved = localStorage.getItem(KEY) === '1'; } catch {}
  setFocus(saved);
  document.addEventListener('keydown', (e) => { if (!typing(e) && !e.ctrlKey && !e.metaKey && !e.altKey && e.key.toLowerCase() === 'f') setFocus(!document.documentElement.classList.contains('focus')); });
}

// [ and ] jump between steps
if (stepHeads.length) {
  document.addEventListener('keydown', (e) => {
    if (typing(e) || (e.key !== '[' && e.key !== ']')) return;
    const tops = stepHeads.map((h) => h.getBoundingClientRect().top);
    const i = e.key === ']' ? tops.findIndex((t) => t > 130) : tops.map((t) => t < -10).lastIndexOf(true);
    if (i >= 0) { e.preventDefault(); stepHeads[i].scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  });
}

// Deliverables become a checklist saved in this browser
const dh = document.getElementById('deliverables');
const dl = dh?.nextElementSibling;
if (dl && (dl.tagName === 'OL' || dl.tagName === 'UL')) {
  const KEY = 'cfdl-deliv:' + location.pathname;
  let st: Record<string, boolean> = {}; try { st = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch {}
  dl.classList.add('checklist');
  const items = Array.from(dl.children) as HTMLElement[];
  const count = document.createElement('span'); count.className = 'deliv-count';
  dh!.append(count);
  const upd = () => { const n = items.filter((_, i) => st[i]).length; count.textContent = `${n}/${items.length}`; count.classList.toggle('all', n === items.length); };
  items.forEach((li, i) => {
    const cb = document.createElement('input'); cb.type = 'checkbox'; cb.checked = !!st[i]; cb.setAttribute('aria-label', 'Done');
    li.classList.toggle('done', cb.checked);
    cb.addEventListener('change', () => { st[i] = cb.checked; li.classList.toggle('done', cb.checked); try { localStorage.setItem(KEY, JSON.stringify(st)); } catch {} upd(); });
    li.prepend(cb);
  });
  upd();
}

// Figure lightbox
const lb = document.createElement('div');
lb.className = 'lightbox'; lb.hidden = true; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Figure');
lb.innerHTML = '<button type="button" class="lb-close" aria-label="Close">×</button><img alt="" /><p class="lb-cap"></p>';
document.body.append(lb);
const lbImg = lb.querySelector('img')!, lbCap = lb.querySelector<HTMLElement>('.lb-cap')!;
const closeLb = () => { lb.hidden = true; document.documentElement.classList.remove('lb-open'); };
lb.addEventListener('click', (e) => { if (e.target !== lbImg) closeLb(); });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !lb.hidden) closeLb(); });
main?.querySelectorAll<HTMLImageElement>('img').forEach((img) => {
  if (img.closest('a')) return;
  img.classList.add('zoomable');
  img.addEventListener('click', () => {
    lbImg.src = img.currentSrc || img.src; lbImg.alt = img.alt;
    lbCap.textContent = img.closest('figure')?.querySelector('figcaption')?.textContent || img.alt || '';
    lb.hidden = false; document.documentElement.classList.add('lb-open');
    lb.querySelector<HTMLButtonElement>('.lb-close')!.focus();
  });
});

// Figures: wide schematics in the question aside go on top at full width; neighbouring tall/square figures sit side by side
document.querySelectorAll<HTMLElement>('.q-aside').forEach((a) => {
  // Markdown "image paragraph + muted caption paragraph" becomes a proper figure card
  a.querySelectorAll<HTMLImageElement>(':scope > p > img').forEach((img) => {
    const p = img.parentElement!; if (p.children.length !== 1) return;
    const fig = document.createElement('figure'); fig.className = 'figure';
    const cap = p.nextElementSibling;
    p.before(fig); fig.append(img); p.remove();
    if (cap?.matches('p.muted')) { const fc = document.createElement('figcaption'); fc.innerHTML = cap.innerHTML; cap.remove(); fig.append(fc); }
  });
});
document.querySelectorAll<HTMLElement>('.q-grid').forEach((g) => {
  const img = g.querySelector<HTMLImageElement>('.q-aside img');
  const w = Number(img?.getAttribute('width')), h = Number(img?.getAttribute('height'));
  if (img && w && h && w / h > 1.45) g.classList.add('q-wide');
});
main?.querySelectorAll<HTMLElement>('.figure[data-ar]').forEach((f) => {
  const next = f.nextElementSibling as HTMLElement | null;
  if (f.parentElement?.classList.contains('fig-row') || !next?.matches('.figure[data-ar]')) return;
  if (Number(f.dataset.ar) < 1.25 && Number(next.dataset.ar) < 1.25) {
    const row = document.createElement('div'); row.className = 'fig-row';
    f.before(row); row.append(f, next);
  }
});
// "Fig. P01-2." label in captions in bold
main?.querySelectorAll<HTMLElement>('figcaption').forEach((c) => {
  const tn = c.firstChild;
  const m = tn?.nodeType === 3 ? tn.textContent?.match(/^\s*(Fig\.\s*[A-Z0-9][\w.-]*?\.)\s/) : null;
  if (!tn || !m) return;
  tn.textContent = tn.textContent!.slice(m[0].length);
  const b = document.createElement('b'); b.className = 'fig-label'; b.textContent = m[1] + ' ';
  c.prepend(b);
});
