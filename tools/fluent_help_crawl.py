import re,html,os,time,urllib.request,ssl,sys
B='https://ansyshelp.ansys.com/public/views/secured/corp/v252/en/flu_ug/'
D='/tmp/fluug/'; seen=set(); q=['flu_ug.html']; n=0
ctx=ssl.create_default_context(cafile=os.path.expanduser('~/.ccr/ca-bundle.crt')) if os.path.exists(os.path.expanduser('~/.ccr/ca-bundle.crt')) else None
while q and n<2500:
    p=q.pop(0)
    if p in seen: continue
    seen.add(p); f=D+p
    if not os.path.exists(f):
        try:
            s=urllib.request.urlopen(B+p,timeout=30,context=ctx).read().decode('utf8','replace'); open(f,'w').write(s); time.sleep(0.1)
        except Exception as e: print('ERR',p,e,file=sys.stderr); continue
    s=open(f).read(); n+=1
    for h in re.findall(r'href="([A-Za-z0-9_.\-]+\.html)',s):
        if h not in seen: q.append(h)
print('pages',n)
