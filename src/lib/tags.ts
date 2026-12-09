import { getCollection } from 'astro:content';
import { getProblems } from './problems';
import { url, problemUrl } from './url';
export interface TagItem { title: string; href: string; type: string }
const norm = (t: string) => t.toLowerCase().replace(/[^a-z0-9+]+/g, '-').replace(/^-|-$/g, '');
/** Tag → items, from `topics` (all types) and `physics` (problems). */
export async function getTagIndex(): Promise<Map<string, TagItem[]>> {
  const map = new Map<string, TagItem[]>();
  const add = (tags: string[], item: TagItem) => tags.map(norm).filter(Boolean).forEach((t) => map.set(t, [...(map.get(t) || []), item]));
  for (const p of await getProblems()) add([...p.data.topics, ...p.data.physics], { title: `${p.data.id} · ${p.data.title}`, href: problemUrl(p.data.id), type: 'problem' });
  for (const p of await getCollection('pages')) add(p.data.topics, { title: p.data.title, href: url(`/${p.id.replace(/\/index$/, '')}/`), type: p.data.type });
  for (const b of await getCollection('blog')) add(b.data.topics, { title: b.data.title, href: url(`/blog/${b.id}/`), type: 'post' });
  return map;
}
