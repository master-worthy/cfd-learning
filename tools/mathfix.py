import re,sys,glob
SPEC=[
 (r'Cf·√Re_x', r'$C_f\sqrt{Re_x}$'),
 (r'C<sub>f</sub>·√Re<sub>x</sub>', r'$C_f\sqrt{Re_x}$'),
 (r'1/√Re_x', r'$1/\sqrt{Re_x}$'),
 (r'η = y√\(U/νx\)', r'$\eta = y\sqrt{U/(\nu x)}$'),
 (r'Cf = τw/\(½ρU²\)', r'$C_f = \tau_w/(\tfrac{1}{2}\rho U^2)$'),
 (r'Re_x = Ux/ν', r'$Re_x = Ux/\nu$'),
 (r'Re_L = ρUL/μ', r'$Re_L = \rho U L/\mu$'),
 (r'Re = ρŪD/μ', r'$Re = \rho \bar{U} D/\mu$'),
]
GREEK={'α':r'\alpha','β':r'\beta','γ':r'\gamma','δ':r'\delta','ε':r'\varepsilon','η':r'\eta','θ':r'\theta','κ':r'\kappa','λ':r'\lambda','μ':r'\mu','ν':r'\nu','ρ':r'\rho','σ':r'\sigma','τ':r'\tau','φ':r'\phi','ψ':r'\psi','ω':r'\omega','Δ':r'\Delta','Ω':r'\Omega','Ψ':r'\Psi'}
def tex(t):
    t=t.replace('²','^2').replace('³','^3').replace('−','-').replace('·',r'\cdot ').replace('×',r'\times ')
    for k,v in GREEK.items(): t=t.replace(k,v+' ')
    return t.strip()
TOK=r'(?<![\w$\\])([A-Za-zα-ωΑ-Ω]{1,3})'
def subsup(m):
    base,sub,sup=m.group(1),m.group(2),m.group(3)
    out=tex(base)
    if sub is not None: out+='_{'+tex(sub)+'}'
    if sup is not None: out+='^{'+tex(sup)+'}'
    return '$'+out+'$'
RULES=[
 (re.compile(TOK+r'(?:<sub>([^<|$]{1,14})</sub>)(?:<sup>([^<|$]{1,10})</sup>)?'), subsup),
 (re.compile(TOK+r'()(?:<sup>([^<|$]{1,10})</sup>)'), lambda m: '$'+tex(m.group(1))+'^{'+tex(m.group(3))+'}$'),
 (re.compile(r'(?<![\w$\\])Re_(x|L|D|τ|θ|b)\b'), lambda m: '$Re_{'+tex(m.group(1))+'}$'),
 (re.compile(r'(?<![\w$\\])Reτ'), lambda m: r'$Re_\tau$'),
 (re.compile(r'δ\*'), lambda m: r'$\delta^*$'),
 (re.compile(r'(?<![\w$\\])δ99\b'), lambda m: r'$\delta_{99}$'),
 (re.compile(r'(?<![\w$\\])τw\b'), lambda m: r'$\tau_w$'),
 (re.compile(r'(?<![\w$\\])u_?τ'), lambda m: r'$u_\tau$'),
 (re.compile(r'(?<![\w$\\])y⁺'), lambda m: r'$y^+$'),
 (re.compile(r'(?<![\w$\\/])Cf\b'), lambda m: r'$C_f$'),
 (re.compile(r'(?<![\w$\\/])u/U\b'), lambda m: r'$u/U$'),
 (re.compile(r'(?<![\w$\\])ψ(min|max)\b'), lambda m: r'$\psi_{'+m.group(1)+'}$'),
 (re.compile(r'(?<![\w$\\])([uv])(min|max)\b'), lambda m: '$'+m.group(1)+'_{'+m.group(2)+'}$'),
 (re.compile(r'√\(([^()|$]{1,20})\)'), lambda m: r'$\sqrt{'+tex(m.group(1))+'}$'),
 (re.compile(r'√([A-Za-z](?:_\w)?)'), lambda m: r'$\sqrt{'+tex(m.group(1))+'}$'),
]
def outside(seg,f):
    parts=re.split(r'(\$[^$]*\$)',seg)
    for i in range(0,len(parts),2): parts[i]=f(parts[i])
    return ''.join(parts)
def fix_text(seg):
    for a,b in SPEC: seg=outside(seg,lambda t,a=a,b=b: re.sub(a,lambda m:b,t))
    for rx,fn in RULES: seg=outside(seg,lambda t,rx=rx,fn=fn: rx.sub(fn,t))
    seg=re.sub(r'\$\s*\$','',seg)
    seg=re.sub(r'\$([^$]+)\$(·|\s?)\$([^$]+)\$', lambda m: '$'+m.group(1)+(r'\,' if m.group(2) else ' ')+m.group(3)+'$' if m.group(2)=='·' else m.group(0), seg)
    return seg
def fix_line(line):
    # split out inline code and existing math
    parts=re.split(r'(`[^`]*`|\$[^$]*\$|!\[[^\]]*\]\([^)]*\)|\]\([^)]*\)|<[^>]*?(?:alt|caption|src|href|label|title)=[^>]*>)',line)
    for i in range(0,len(parts),2): parts[i]=fix_text(parts[i])
    return ''.join(parts)
def process(path):
    s=open(path).read(); lines=s.split('\n'); out=[]; fm=0; code=False; n=0
    for l in lines:
        if l.strip()=='---' and fm<2 and (fm==1 or not out): fm+=1; out.append(l); continue
        if fm==1: out.append(l); continue
        if l.lstrip().startswith('```'): code=not code; out.append(l); continue
        if '$$' in l:
            if l.count('$$')==1: code=not code
            out.append(l); continue
        if code or l.lstrip().startswith(('import ','<p class','<Figure','<MenuPath','<p ','<div','<CsvTable','<Downloads')): out.append(l); continue
        nl=fix_line(l)
        if nl!=l: n+=1
        out.append(nl)
    return '\n'.join(out),n
if __name__=='__main__':
    mode=sys.argv[1]
    for p in sys.argv[2:]:
        new,n=process(p)
        if n:
            if mode=='apply': open(p,'w').write(new)
            print(n,p)
