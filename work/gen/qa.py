# 생성 기록 QA: 학습에 안 쓴 엔진 경기(홀드아웃)의 실제 점수·골·도움을 그대로 두고 세부 기록을 생성해 엔진 기록과 비교
# 사용: python3 qa.py model.json holdout.json [반복=3]
import json,sys,numpy as np,collections
M=json.load(open(sys.argv[1]));d=json.load(open(sys.argv[2]));REP=int(sys.argv[3]) if len(sys.argv)>3 else 3
AT,KS=d['AT'],d['KS'];KI={k:i for i,k in enumerate(KS)};NA=len(AT)
rng=np.random.default_rng(7)
NH=M['nh']
def feats(r):
  at=r[12:12+NA];st,cp=r[12+NA],r[13+NA];hb=r[14+NA] or [];dh=r[15+NA] or [];S=r[-1];ds=r[11] or ''
  hb=(list(hb)+[0]*NH)[:NH];dh=(list(dh)+[0,0])[:2]
  return np.array([1,r[6]/5,(r[7]-75)/5,r[8],r[9],S[KI['g']],S[KI['a']]]+[(v-12)/4 for v in at]+[(st-12)/4,(cp-12)/4,1 if ds[:1] in('S','K') else 0,1 if ds[:1] in('C','T','P') else 0]+hb+dh+[1 if r[14+NA] else 0])
R=[r for r in d['rows'] if r[4]>=80 and r[2] in M['pos']]  # 생성은 90분 선발 기준
def gen(r):
  P=M['pos'][r[2]];X=feats(r);S=r[-1];o={'g':S[KI['g']],'a':S[KI['a']]}
  for k,(w,kk) in P['cnt'].items():
    l=np.exp(min(8,X@np.array(w)))*rng.gamma(kk)/kk*(r[4]/90)
    o[k]=round(l,3) if k in('xg','xa') else rng.poisson(l)
  for k,(b,w) in P['rat'].items():
    p=1/(1+np.exp(-(X@np.array(w))));o[k]=rng.binomial(int(o.get(b,0)),p)
  o['sh']=max(o.get('sh',0),o['g'])
  if 'so' in P:o['so']=o['g']+rng.binomial(int(o['sh']-o['g']),1/(1+np.exp(-(X@np.array(P['so'])))))
  if 'xg' in P:
    w,kk=P['xg'];n=o.get('sh',0);o['xg']=n*np.exp(min(3,X@np.array(w)))*rng.gamma(kk*n)/(kk*n) if n else 0
  if 'xa' in P:
    w0,w1,kk=P['xa'];o['xa']=np.exp(min(3,X@np.array(w1)))*rng.gamma(kk)/kk if rng.random()<1/(1+np.exp(-(X@np.array(w0)))) else 0
  return o
# GK 선방: 같은 경기 상대 유효슈팅 − 실점 → 경기 단위로 묶어 처리
byM=collections.defaultdict(list)
for r in R:byM[(r[0],r[7],r[6],r[8],r[9])].append(r)
STK=['sh','so','xg','kp','xa','bc','pa','pc','tc','at','aw','ta','tkw','da','dw','it','fc','cr','crc','tb','ca','rn','sv','r']
E=collections.defaultdict(lambda:collections.defaultdict(list));Gn=collections.defaultdict(lambda:collections.defaultdict(list))
PL=collections.defaultdict(lambda:{'e':collections.Counter(),'g':collections.Counter(),'n':0,'pos':''})
for rep in range(REP):
  for r in R:
    o=gen(r)
    # 평점
    P=M['pos'][r[2]];RK,b,sd=P['r'];S=r[-1]
    if r[2]=='GK':o['sv']=S[KI['sv']]  # 상대 기록 없이 비교하므로 GK 선방은 엔진 값 사용(별도 확인)
    rr=b[0]+sum(b[i+1]*o.get(k,S[KI[k]] if k in KI else 0) for i,k in enumerate(RK));n=len(RK)
    rr+=b[n+1]*(r[8]>r[9])+b[n+2]*(r[8]==r[9])+b[n+3]*r[8]+b[n+4]*r[9]+rng.normal()*sd;o['r']=round(min(9.8,max(5,rr)),1)
    for k in STK:
      Gn[r[2]][k].append(o.get(k,0))
      if rep==0:E[r[2]][k].append(S[KI[k]])
    pk=(r[1]);PL[pk]['pos']=r[2]
    if rep==0:
      PL[pk]['n']+=1
      for k in STK:PL[pk]['e'][k]+=S[KI[k]]
    for k in STK:PL[pk]['g'][k]+=o.get(k,0)/REP
print('== 경기 단위: 포지션별 평균(엔진/생성)·SD(엔진/생성) — 차이 10% 넘으면 *')
bad=0
for g in M['pos']:
  line=[]
  for k in STK:
    e=np.array(E[g][k],float);q=np.array(Gn[g][k],float)
    if e.mean()<.05:continue
    dm=q.mean()/e.mean()-1;dsd=q.std()/max(e.std(),1e-9)-1;f='*' if abs(dm)>.1 or abs(dsd)>.15 else ''
    if f:bad+=1
    line.append('%s %.2f/%.2f sd%.2f/%.2f%s'%(k,e.mean(),q.mean(),e.std(),q.std(),f))
  print(g,len(E[g]['sh']),' | '.join(line))
print('기준 밖 항목',bad)
# 선수 단위(여러 경기 누적) 상위권 겹침: 3경기 이상 출전 선수, 90분당
print('== 선수 누적: 엔진 vs 생성 순위 상관(스피어만)·상위 20 겹침')
from itertools import islice
def rank(v):return np.argsort(np.argsort(v))
Pl=[(k,v) for k,v in PL.items() if v['n']>=3]
for k in ['xg','sh','kp','xa','pa','pc','ta','it','dw','aw','r']:
  e=np.array([v['e'][k]/v['n'] for _,v in Pl]);q=np.array([v['g'][k]/v['n'] for _,v in Pl])
  rho=np.corrcoef(rank(e),rank(q))[0,1];te=set(np.argsort(-e)[:20]);tq=set(np.argsort(-q)[:20])
  print('  %-3s 선수 %d명 상관 %.2f 상위20 겹침 %d  엔진 p95 %.2f 생성 p95 %.2f'%(k,len(Pl),rho,len(te&tq),np.percentile(e,95),np.percentile(q,95)))
# 드리블 성장 점수(dw + .1*ca) 경기당: 포지션·유형별
print('== 드리블 성장 점수 경기당(엔진/생성)')
for g in ['W','AM','ST','CM','FB']:
  e=np.array(E[g]['dw'])+.1*np.array(E[g]['ca']);q=(np.array(Gn[g]['dw'])+.1*np.array(Gn[g]['ca']))
  print('  %s %.2f / %.2f'%(g,e.mean(),q.mean()))
