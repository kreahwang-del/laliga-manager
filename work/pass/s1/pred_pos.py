import json,math,collections
W=[0.7361, -0.4924, 0.0214, -0.6294, 0.2179, 0.8982, 1.454, 0.3935, -1.4119, 0.6214, -0.9894, -0.2803, 0.2903, 0.2112, -0.4722, -0.1898, -0.8858, -0.1422, -0.836, 0.4575, -1.0813]
sig=lambda z:1/(1+math.exp(-z))
c=collections.defaultdict(lambda:[0,0,0])
for l in open('/home/claude/work/s360/p360.jsonl'):
    g,px,dx,d,up,od,pd,ok,h,ln,dy=json.loads(l)
    d=max(d,1);lof=1 if h=='H' else 0;pp=min(pd,10);op=min(od,10)
    tx=px+dx;ty=None
    f=[1,d/10,(d/10)**2,dx/d,1 if dx<-3 else 0,pp/5,op/5,min(ln,6)/3,lof,lof*d/10,0,1 if px>70 else 0,0,1 if abs(dy)>28 else 0,max(0,2.5-op),max(0,2-pp),lof*op/5,max(0,dx)/10*(d/10),0,0,0]
    p=sig(sum(a*b for a,b in zip(W,f)))
    for k in [g,'all']:q=c[k];q[0]+=1;q[1]+=ok;q[2]+=p
for g in ['all','CB','FB','DM','CM','AM','W','ST']:
    q=c[g];print(g,q[0],'actual %.3f model %.3f diff %+.3f'%(q[1]/q[0],q[2]/q[0],q[1]/q[0]-q[2]/q[0]))
