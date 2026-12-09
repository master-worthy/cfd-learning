// Typeset plain-ASCII labels from CSV/JSON data (alpha_c, Re^0.687, p_in - p_out) as HTML:
// Greek names become letters, _x becomes a subscript, ^y a superscript, " - " a minus sign.
const GREEK: Record<string, string> = {
  alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', epsilon: 'ε', eta: 'η', theta: 'θ', kappa: 'κ', lambda: 'λ',
  mu: 'μ', nu: 'ν', rho: 'ρ', sigma: 'σ', tau: 'τ', phi: 'φ', psi: 'ψ', omega: 'ω', Delta: 'Δ', Omega: 'Ω',
};
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
export function fmt(raw: string | undefined | null): string {
  if (raw === undefined || raw === null) return '';
  let s = esc(String(raw));
  if (/^[-+]?[\d.,eE+\- ]+%?$/.test(s.trim())) return s.replace(/^-/, '−');
  s = s.replace(/\b(alpha|beta|gamma|delta|epsilon|eta|theta|kappa|lambda|mu|nu|rho|sigma|tau|phi|psi|omega|Delta|Omega)(?=_|\b|\d)/g, (m) => GREEK[m]);
  s = s.replace(/([A-Za-zα-ωΔΩ])_\{?([A-Za-z0-9,]+)\}?/g, '$1<sub>$2</sub>');
  s = s.replace(/\^\{?([-+]?[\d.\/]+)\}?/g, '<sup>$1</sup>');
  s = s.replace(/ - /g, ' − ');
  return s;
}
