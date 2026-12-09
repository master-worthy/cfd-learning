// Styles any Markdown table whose header row contains a "Pick" column as a decision table:
// adds class="decision-table" and marks the Pick cells with class="pick".
// Template: project/01-page-template.md, "Decision-table format".
function text(node) {
  if (!node) return '';
  if (node.type === 'text') return node.value;
  return (node.children || []).map(text).join('');
}
function walk(node, fn) {
  fn(node);
  (node.children || []).forEach((c) => walk(c, fn));
}
function rowsOf(section) {
  return (section.children || []).filter((c) => c.type === 'element' && c.tagName === 'tr');
}
function cellsOf(tr) {
  return (tr.children || []).filter((c) => c.type === 'element' && (c.tagName === 'td' || c.tagName === 'th'));
}
function addClass(el, cls) {
  el.properties = el.properties || {};
  const cur = el.properties.className || [];
  el.properties.className = [...(Array.isArray(cur) ? cur : [cur]), cls];
}
export default function rehypeDecisionTable() {
  return (tree) => {
    walk(tree, (node) => {
      if (node.type !== 'element' || node.tagName !== 'table') return;
      const thead = (node.children || []).find((c) => c.tagName === 'thead');
      const tbody = (node.children || []).find((c) => c.tagName === 'tbody');
      if (!thead) return;
      const head = rowsOf(thead)[0];
      if (!head) return;
      const headers = cellsOf(head).map((c) => text(c).trim().toLowerCase());
      const pick = headers.indexOf('pick');
      addClass(node, 'data-table');
      if (pick === -1) return;
      addClass(node, 'decision-table');
      addClass(cellsOf(head)[pick], 'pick');
      if (tbody) rowsOf(tbody).forEach((tr) => { const c = cellsOf(tr)[pick]; if (c) addClass(c, 'pick'); });
    });
  };
}
