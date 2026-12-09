// Learner progress, stored only in this browser's localStorage (PLAN.md, "Learner progress").
// Nothing is sent anywhere. Export/import as JSON to move between devices.
export interface ProblemProgress { done: boolean; track?: string; note?: string; date?: string }
export interface Progress { version: 1; problems: Record<string, ProblemProgress>; tracks: Record<string, string>; software?: string }

const KEY = 'cfdl:progress';
const empty = (): Progress => ({ version: 1, problems: {}, tracks: {} });

export function load(): Progress {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return empty();
    const p = JSON.parse(raw);
    return { ...empty(), ...p, problems: p.problems || {}, tracks: p.tracks || {} };
  } catch { return empty(); }
}
export function save(p: Progress) {
  try { localStorage.setItem(KEY, JSON.stringify(p)); } catch { /* storage blocked: progress just isn't kept */ }
  window.dispatchEvent(new CustomEvent('cfdl:progress'));
}
export function setDone(id: string, done: boolean, extra: Partial<ProblemProgress> = {}) {
  const p = load();
  p.problems[id] = { ...(p.problems[id] || {}), ...extra, done, date: new Date().toISOString().slice(0, 10) };
  save(p);
}
export function setTrack(id: string, track: string) { const p = load(); p.tracks[id] = track; save(p); }
export function setSoftware(sw: string) { const p = load(); p.software = sw; save(p); }
export function doneIds(): string[] { const p = load(); return Object.keys(p.problems).filter((k) => p.problems[k].done); }
export function exportJson(): string { return JSON.stringify(load(), null, 2); }
export function importJson(text: string): number {
  const data = JSON.parse(text);
  if (!data || typeof data !== 'object' || typeof data.problems !== 'object') throw new Error('Not a CFD Learning progress file');
  const cur = load();
  const merged: Progress = { version: 1, problems: { ...cur.problems, ...data.problems }, tracks: { ...cur.tracks, ...(data.tracks || {}) }, software: data.software || cur.software };
  save(merged);
  return Object.keys(data.problems).length;
}
export function clearAll() { save(empty()); }
