import json,collections
DB=collections.Counter()
for j in range(4):
    d=json.load(open(f'/tmp/p0_{j}.json'))
    for k,v in d['DB'].items():
        if k.startswith('pk_'): DB[k]+=v
R=json.load(open('/home/claude/work/sbp/cat_real.json'))
G=['CB','FB','DM','CM','AM','W','ST']
cats=sorted({k.split('|')[1] for k in R})
eg=collections.defaultdict(lambda:[0,0]);rg=collections.defaultdict(lambda:[0,0])
for k,v in DB.items():
    p=k[3:].split('_');g=p[0];c=p[1]
    if len(p)==3: eg[(g,c)][1]+=v
    else: eg[(g,c)][0]+=v
for k,v in R.items():
    p=k.split('|')
    if len(p)==3: rg[(p[0],p[1])][1]+=v
    else: rg[(p[0],p[1])][0]+=v
print('engine groups',sorted({k[0] for k in eg}))
for g in G:
    et=sum(v[0] for k,v in eg.items() if k[0]==g); rt=sum(v[0] for k,v in rg.items() if k[0]==g)
    if not et or not rt: print(g,'missing',et,rt);continue
    print(f'== {g}  eng n={et} ok={sum(v[1] for k,v in eg.items() if k[0]==g)/et:.3f}  real n={rt} ok={sum(v[1] for k,v in rg.items() if k[0]==g)/rt:.3f}')
    for c in cats:
        e=eg.get((g,c),[0,0]);r=rg.get((g,c),[0,0])
        print(f'  {c:4s} share e{e[0]/et:.3f} r{r[0]/rt:.3f}  ok e{(e[1]/e[0] if e[0] else 0):.3f} r{(r[1]/r[0] if r[0] else 0):.3f}')
