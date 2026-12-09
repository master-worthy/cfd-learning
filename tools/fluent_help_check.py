"""Mark Fluent "check" rows as "help ✓" when their option labels appear in the public Fluent 2025 R2 User's Guide.

1. python3 tools/fluent_help_crawl.py   (downloads the public flu_ug pages to /tmp/fluug/, not redistributed)
2. convert them to text (see SESSION_LOG 2026-12-09) into /tmp/fluug/txt/
3. python3 tools/fluent_help_check.py report <solution.mdx ...>   then   ... apply <solution.mdx ...>
A row is marked only when its specific labels (the "You will see" leaf and the picked option names, not generic
words like Type or Methods) all occur on one help page; the row then links to that page. Values are not checked.
"""
import re,glob,sys,json
B='https://ansyshelp.ansys.com/public/views/secured/corp/v252/en/flu_ug/'
docs={f.split('/')[-1][:-4]:open(f).read() for f in glob.glob('/tmp/fluug/txt/*.txt')}
docs.pop('toc',None); docs.pop('flu_ug',None)
def clean(t):
    t=re.sub(r'<[^>]+>','',t); t=t.replace('**','').replace('`','')
    return t.strip()
def labels_from(cell):
    # split on › , ; / and "or", keep capitalised label-like tokens
    parts=re.split(r'›|,|;|/|\(|\)| or | then |:',clean(cell))
    out=[]
    for p in parts:
        p=p.strip().strip('.').strip()
        p=re.sub(r'\s*=.*$','',p)  # drop "= value"
        p=re.sub(r'\s+\d.*$','',p)
        if not p or len(p)<3: continue
        if not re.match(r'[A-Z]',p): continue
        if re.search(r'\d',p): continue
        if len(p.split())>5: continue
        out.append(p)
    return out
def find_page(terms):
    best=None
    for k,v in docs.items():
        if all(t in v for t in terms):
            score=('task_page' in k)*10 + sum(min(v.count(t),20) for t in terms)/20
            if best is None or score>best[0]: best=(score,k)
    return best[1] if best else None
mode=sys.argv[1]; files=sys.argv[2:]
for f in files:
    s=open(f).read()
    a=s.index('## Fluent 2025 R2 solution'); b=s.index('## Fluent reference script')
    sec=s[a:b]; lines=sec.split('\n'); changed=0
    for i,l in enumerate(lines):
        if not l.startswith('|') or l.startswith('|---') or 'You will see' in l: continue
        cells=[c.strip() for c in l.strip().strip('|').split('|')]
        if len(cells)<5 or cells[-1]!='check': continue
        see=labels_from(cells[0]); pick=labels_from(cells[2])
        GEN={'track','check','the','on','off','none','both','any','type','materials','results','reports','report','methods','run calculation','general','monitors','solution','models','time','solver','phases','patch','initialization','residuals','scheme','console','tui','plot','velocity','thermal','temperature','gauge pressure','mass flow rate','flow direction','cell zone conditions','report definitions','reference values','operating conditions','mesh interfaces','spatial','transient','steady','energy','species','interaction','surface','pressure','density','viscosity','materials','secondary phase','injections','tracking','discrete phase'}
        terms=[t for t in see+pick if t.lower() not in ('track','check','the','on','off','none','both','any')]
        specific=[t for t in terms if t.lower() not in GEN]
        if not see or len(specific)<1 or len(terms)<2: continue
        pg=find_page(terms)
        if pg is None:
            pg2=find_page(see)
            if mode=='report': print('  MISS',f.split('/')[-3],'|',cells[0][:50],'|',[t for t in terms if not any(t in v for v in docs.values())][:4])
            continue
        if mode=='report': print('  OK  ',f.split('/')[-3],'|',cells[0][:50],'->',pg, terms)
        if mode=='apply':
            cells[-1]=f'[help ✓]({B}{pg}.html)'; lines[i]='| '+' | '.join(cells)+' |'; changed+=1
    if mode=='apply':
        s=s[:a]+'\n'.join(lines)+s[b:]; open(f,'w').write(s); print(f, changed)
