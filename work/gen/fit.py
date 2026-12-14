# 다른 리그 세부 기록 생성 모델 적합: 엔진 경기 선수 기록 → 포지션별 포아송(과산포)·비율(로지스틱)·평점(선형)
# 사용: python3 fit.py out.json col_*.json
import json,sys,numpy as np
rows=[];AT=KS=None
for f in sys.argv[2:]:
  d=json.load(open(f));AT,KS=d['AT'],d['KS'];rows+=d['rows']
KI={k:i for i,k in enumerate(KS)}
POS=['GK','CB','FB','DM','CM','AM','W','ST']
CNT=['sh','kp','tc','pa','at','ta','da','it','fc','fd','cr','tb','ca','bc','rn']
RAT=[('so','sh'),('pc','pa'),('aw','at'),('tkw','ta'),('dw','da'),('crc','cr')]
NA=len(AT)
NH=None
def feats(r):
  at=r[12:12+NA];st,cp=r[12+NA],r[13+NA];hb=r[14+NA] or [];dh=r[15+NA] or [];S=r[-1];ds=r[11] or ''
  hb=(list(hb)+[0]*NH)[:NH];dh=(list(dh)+[0,0])[:2]
  return [1,r[6]/5,(r[7]-75)/5,r[8],r[9],S[KI['g']],S[KI['a']]]+[(v-12)/4 for v in at]+[(st-12)/4,(cp-12)/4,1 if ds[:1] in('S','K') else 0,1 if ds[:1] in('C','T','P') else 0]+hb+dh+[1 if r[14+NA] else 0]
NH=max(len(r[14+NA] or []) for r in rows)
FN=['c','d','team','gf','ga','g','a']+AT+['str','comp','dsSK','dsCTP']+['hab%d'%i for i in range(NH)]+['dh0','dh1','hasHab']
def pois(X,y,off,lam=1.0):
  w=np.zeros(X.shape[1]);w[0]=np.log(max(y.mean(),1e-3))
  R=lam*np.eye(len(w));R[0,0]=0
  for it in range(30):
    mu=np.exp(np.clip(X@w+off,-20,8));g=X.T@(y-mu)-R@w;H=(X*mu[:,None]).T@X+R+1e-8*np.eye(len(w));dw=np.linalg.solve(H,g);w+=dw
    if np.abs(dw).max()<1e-7:break
  mu=np.exp(X@w+off);den=((y-mu)**2-mu).sum();k=float((mu**2).sum()/den) if den>0 else 50.
  return w,min(max(k,.3),50.)
def logi(X,k,n,lam=1.0):
  w=np.zeros(X.shape[1]);R=lam*np.eye(len(w));R[0,0]=0
  for it in range(30):
    p=1/(1+np.exp(-(X@w)));g=X.T@(k-n*p)-R@w;H=(X*(n*p*(1-p))[:,None]).T@X+R+1e-8*np.eye(len(w));dw=np.linalg.solve(H,g);w+=dw
    if np.abs(dw).max()<1e-7:break
  return w
M={'feat':FN,'nh':NH,'pos':{}}
for g in POS:
  R=[r for r in rows if r[2]==g and r[4]>=80]  # 생성은 90분 선발 기준(교체 투입 선수의 분당 파울 등이 달라 제외)
  if len(R)<200:print('skip',g,len(R));continue
  X=np.array([feats(r) for r in R],float);off=np.zeros(len(R))
  Y={k:np.array([r[-1][KI[k]] for r in R],float) for k in KS}
  P={'n':len(R),'cnt':{},'rat':{}}
  for k in CNT:
    if Y[k].sum()<5:continue
    w,kk=pois(X,Y[k],off);P['cnt'][k]=[np.round(w,4).tolist(),round(kk,3)]
  # xG: 슈팅 1개당 xG(로그선형, 오프셋 log 슈팅), 슈팅당 감마 → 경기 xG = 슈팅 수 × 평균 × Gamma(k·슈팅)/(k·슈팅)
  m=Y['sh']>0
  if m.sum()>50:
    w,_=pois(X[m],Y['xg'][m],np.log(Y['sh'][m]));mu=np.exp(X[m]@w)
    k=float((Y['sh'][m]*mu**2).sum()/((Y['xg'][m]-Y['sh'][m]*mu)**2).sum());P['xg']=[np.round(w,4).tolist(),round(min(max(k,.2),50),3)]
  # xA: 0보다 큰지(로지스틱) + 크기(로그선형·감마)
  pos=(Y['xa']>0).astype(float)
  if pos.sum()>50:
    w0=logi(X,pos,np.ones(len(pos)));m=pos>0;w1,_=pois(X[m],Y['xa'][m],off[m]*0);mu=np.exp(X[m]@w1)
    k=float((mu**2).sum()/((Y['xa'][m]-mu)**2).sum());P['xa']=[np.round(w0,4).tolist(),np.round(w1,4).tolist(),round(min(max(k,.2),50),3)]
  # 유효 슈팅 = 골 + Bin(슈팅 − 골, p)
  n=Y['sh']-Y['g'];m=n>0
  if m.sum()>50:P['so']=np.round(logi(X[m],(Y['so']-Y['g'])[m],n[m]),4).tolist()
  for a,b in RAT:
    if a=='so':continue
    m=Y[b]>0
    if Y[b][m].sum()<20:continue
    w=logi(X[m],Y[a][m],Y[b][m]);P['rat'][a]=[b,np.round(w,4).tolist()]
  # 평점: 90분 출전만, 특징 = 기록들 + 경기 결과
  m=np.array([r[4]>=80 for r in R])
  RK=['g','a','sh','so','kp','pa','pc','aw','tkw','dw','it','fc','crc','xg','xa','bc','ca','sv','fd']
  Z=np.column_stack([np.ones(m.sum())]+[Y[k][m] for k in RK]+[np.array([r[8]>r[9] for r in R])[m],np.array([r[8]==r[9] for r in R])[m],np.array([r[8] for r in R],float)[m],np.array([r[9] for r in R],float)[m]])
  b=np.linalg.lstsq(Z,Y['r'][m],rcond=None)[0];res=Y['r'][m]-Z@b
  P['r']=[RK,np.round(b,4).tolist(),round(float(res.std()),3)]
  M['pos'][g]=P;print(g,len(R),'rating resid sd %.3f'%res.std(),{k:v[1] for k,v in P['cnt'].items()})
json.dump(M,open(sys.argv[1],'w'))
