import json,collections,sys
pre=sys.argv[1] if len(sys.argv)>1 else 'l'
E=[]
for j in range(4):E+=json.load(open(f'/tmp/{pre}_{j}.json'))['L']
R=[json.loads(l) for l in open('/home/claude/work/s360/p360.jsonl')]
z=lambda x:'D' if x<35 else 'M' if x<70 else 'A'
ce=collections.defaultdict(lambda:[0,0,0]);cr=collections.defaultdict(lambda:[0,0,0])
for r in E:
    for k in [(r[0],'*'),(r[0],z(r[1]))]:q=ce[k];q[0]+=1;q[1]+=r[4]<2;q[2]+=r[6]
for r in R:
    for k in [(r[0],'*'),(r[0],z(r[1]))]:q=cr[k];q[0]+=1;q[1]+=r[6]<2;q[2]+=r[7]
print('grp  zone  nd<2 eng/real   ok eng/real(360)')
for g in ['CB','FB','DM','CM','AM','W','ST']:
    for zz in '*DMA':
        e=ce[(g,zz)];r=cr[(g,zz)]
        if e[0]<50 or r[0]<50:continue
        print(f'{g:3s} {zz}  {e[1]/e[0]:.2f}/{r[1]/r[0]:.2f}   {e[2]/e[0]:.3f}/{r[2]/r[0]:.3f}  n{e[0]}')
