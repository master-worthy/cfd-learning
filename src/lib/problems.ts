import { getCollection, type CollectionEntry } from 'astro:content';
import catalogue from '../data/catalogue.json';
import fs from 'node:fs';
import path from 'node:path';

export type Problem = CollectionEntry<'problems'>;
export interface CatItem { id: string; title: string; ref: string; entry?: Problem }
export interface CatLevel { key: string; name: string; short: string; competencies: string; physics: string; goals?: string[]; order?: string; problems: CatItem[] }

/** Published problems (draft: false), ordered by id. */
export async function getProblems(): Promise<Problem[]> {
  const all = await getCollection('problems', (p) => import.meta.env.DEV || !p.data.draft);
  return all.sort((a, b) => order(a.data.id) - order(b.data.id));
}
export function order(id: string): number {
  const m = id.match(/^L(\d+)-P(\d+)$/); if (m) return Number(m[1]) * 100 + Number(m[2]);
  const c = id.match(/^CERT-(\d)$/); return c ? 900 + Number(c[1]) : 999;
}
/** The full catalogue (PLAN.md "Problem catalogue"), with built problems attached. */
export async function getCatalogue(): Promise<CatLevel[]> {
  const built = new Map((await getProblems()).map((p) => [p.data.id, p]));
  return (catalogue.levels as CatLevel[]).map((l) => ({ ...l, problems: l.problems.map((p) => ({ ...p, entry: built.get(p.id) })) }));
}
export function levelOf(id: string): string { return id.startsWith('CERT') ? 'CERT' : id.slice(1, id.indexOf('-')); }
/** Folder of a problem entry relative to src/content/problems, e.g. "L1/P01-lid-driven-cavity". */
export function folderOf(p: Problem): string { return (p.filePath || '').replace(/^.*src\/content\/problems\//, '').replace(/\/index\.md$/, ''); }
/** Byte size of a download in public/files/<ID>/, or null if the file is missing. */
export function fileSize(id: string, file: string): number | null {
  try { return fs.statSync(path.join(process.cwd(), 'public', 'files', id, file)).size; } catch { return null; }
}
export function prettySize(n: number | null): string {
  if (n === null) return 'pending';
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(0)} KB`;
  return `${(n / 1024 / 1024).toFixed(1)} MB`;
}
export const trackInfo: Record<string, { name: string; from: string; practises: string }> = {
  A: { name: 'A · Full', from: 'the drawing or geometry file', practises: 'geometry, mesh, setup, solve, post' },
  B: { name: 'B · Mesh', from: 'the geometry file', practises: 'meshing only, checked against the reference mesh statistics' },
  C: { name: 'C · Solver', from: 'a ready mesh', practises: 'setup, solve, post, checked against the answer key' },
  S: { name: 'S · Setup drill', from: 'a ready mesh', practises: 'setup only, no run, checked against the Track S checklist' },
};
export const badgeLabels: [keyof Problem['data']['badges'], string][] = [
  ['answer', 'Answer key'], ['fluent_paths', 'Fluent paths'], ['fluent_script', 'Fluent settings'], ['esi', 'OpenFOAM ESI'], ['foundation', 'OpenFOAM Foundation'],
];
export function badgeState(v: string | number): { cls: string; text: string } {
  switch (v) {
    case 'pass': return { cls: 'pass', text: 'passed' };
    case 'published': return { cls: 'pass', text: 'published' };
    case 'guide': return { cls: 'pass', text: 'user guide' };
    case 'amber': return { cls: 'amber', text: 'passed with a note' };
    case 'na': return { cls: '', text: 'not applicable' };
    default: return { cls: '', text: 'pending' };
  }
}
