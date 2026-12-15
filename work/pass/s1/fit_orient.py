import json,math,numpy as np
W=np.array([0.7361, -0.4924, 0.0214, -0.6294, 0.2179, 0.8982, 1.454, 0.3935, -1.4119, 0.6214, -0.9894, -0.2803, 0.2903, 0.2112, -0.4722, -0.1898, -0.8858, -0.1422, -0.836, 0.4575, -1.0813])
rows=[json.loads(l) for l in open('/home/claude/work/s360/p360b.jsonl')]
G=['CB','FB','DM','CM','AM','W','ST']
off=[];X=[];Y=[];g_=[]
for r in rows:
    g,px,dx,d,up,od,pd,ok,h,ln,dy,ci,hold,cl,cc,gs,incx=r
    d=max(d,1);lof=1 if h=='H' else 0;pp=min(pd,10);op=min(od,10)
    f=[1,d/10,(d/10)**2,dx/d,1 if dx<-3 else 0,pp/5,op/5,min(ln,6)/3,lof,lof*d/10,0,1 if px>70 else 0,0,1 if abs(dy)>28 else 0,max(0,2.5-op),max(0,2-pp),lof*op/5,max(0,dx)/10*(d/10),0,0,0]
    off.append(float(np.dot(W,f)))
    rec=ci is not None and cl<2 and hold>=0
    turn=(1+ci)/2 if rec else 0
    fwdIn=1 if (rec and incx is not None and incx>3) else 0  # received a forward ball (back to goal likely)
    quick=1 if (rec and hold<1.0) else 0
    gsc=1 if gs<2.5 else 0
    X.append([turn,turn*fwdIn,quick,quick*turn,gsc,gsc*fwdIn,fwdIn]);Y.append(ok);g_.append(g)
X=np.array(X,float);Y=np.array(Y,float);off=np.array(off)
names=['turn','turn*fwdIn','quick','quick*turn','gsClose','gs*fwdIn','fwdIn']
def fit(X):
    b=np.zeros(X.shape[1]+1);Xb=np.hstack([np.ones((len(X),1)),X])
    for it in range(25):
        p=1/(1+np.exp(-(off+Xb@b)));Wt=p*(1-p);H=Xb.T@(Xb*Wt[:,None])+1e-6*np.eye(len(b));g=Xb.T@(Y-p);b+=np.linalg.solve(H,g)
    return b,p
b,p=fit(X)
print('coef',dict(zip(['bias']+names,np.round(b,3))))
p0=1/(1+np.exp(-off))
for g in G:
    m=np.array([x==g for x in g_])
    print(g,'act %.3f base %.3f new %.3f | turn mean %.2f fwdIn %.2f gsClose %.2f quick %.2f'%(Y[m].mean(),p0[m].mean(),p[m].mean(),X[m,0].mean(),X[m,6].mean(),X[m,4].mean(),X[m,2].mean()))
