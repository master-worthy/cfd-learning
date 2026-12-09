/** Prefix a site path with the configured base (GitHub Pages serves the site under /<repo>/). */
export function url(path = '/'): string {
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  if (/^(https?:|mailto:|#)/.test(path)) return path;
  const p = path.startsWith('/') ? path : `/${path}`;
  return `${base}${p}`;
}
/** Problem id (L1-P01) to its URL slug (l1-p01). */
export const slugOf = (id: string) => id.toLowerCase();
export const problemUrl = (id: string, tab = '') => url(`/practice/${slugOf(id)}/${tab ? tab + '/' : ''}`);
