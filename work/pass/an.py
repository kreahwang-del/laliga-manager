# 실측 패스 분석: 길이·압박·높이·스루별 성공률, 실패 유형, 선수 기량(난이도 보정 후) 분포
import json,sys,numpy as np,collections
R=[json.loads(l) for f in sys.argv[1:] for l in open(f)]
print('오픈플레이 패스',len(R))
# 필드: 0 mid 1 cid 2 pid 3 name 4 pos 5 x 6 y 7 ex 8 ey 9 len 10 h 11 pres 12 tech 13 cross 14 sw 15 body 16 ok 17 fk
ok=np.array([r[16] for r in R],float);print('전체 성공률 %.3f'%ok.mean())
def tab(name,key):
  d=collections.defaultdict(lambda:[0,0])
  for r in R:k=key(r);d[k][0]+=1;d[k][1]+=r[16]
  print('--',name);[print('  %-14s n=%7d  %.3f'%(k,v[0],v[1]/v[0])) for k,v in sorted(d.items(),key=lambda z:str(z[0]))]
tab('길이',lambda r:'<10' if r[9]<10 else '10-20' if r[9]<20 else '20-30' if r[9]<30 else '30-40' if r[9]<40 else '40+')
tab('압박',lambda r:r[11]);tab('높이',lambda r:r[10]);tab('스루',lambda r:r[12]=='Th')
tab('크로스',lambda r:r[13]);tab('시작 구역',lambda r:'D' if r[5]<40 else 'M' if r[5]<80 else 'A')
tab('길이x압박',lambda r:('<15' if r[9]<15 else '15-30' if r[9]<30 else '30+')+'/p'+str(r[11]))
tab('전진(10m+)',lambda r:'fwd' if r[7]-r[5]>=10 else 'back' if r[7]-r[5]<=-5 else 'lat')
fk=collections.Counter(r[17] for r in R if not r[16]);n0=sum(fk.values());print('실패 유형',{k:round(v/n0,3) for k,v in fk.items()})
th=[r for r in R if r[12]=='Th'];fk2=collections.Counter(r[17] for r in th if not r[16]);print('스루 실패 유형',{k:round(v/max(1,sum(fk2.values())),3) for k,v in fk2.items()})
# xPass 로지스틱(IRLS)
def feat(r):
  L=r[9]/10;dx=(r[7]-r[5])/max(r[9],1);x=r[5]/40;eib=1 if (r[7]>=102 and 18<=r[8]<=62) else 0
  return [1,L,L*L,dx,x,r[11],r[11]*L,r[10]=='H',(r[10]=='H')*L,r[10]=='L',r[12]=='Th',r[13],r[14],r[15]=='H',eib,eib*(r[10]=='H')]
X=np.array([feat(r) for r in R],float);w=np.zeros(X.shape[1])
for it in range(12):
  z=X@w;p=1/(1+np.exp(-z));W=p*(1-p);g=X.T@(ok-p);H=(X*W[:,None]).T@X+1e-6*np.eye(len(w));w+=np.linalg.solve(H,g)
p=1/(1+np.exp(-(X@w)));print('xPass 가중치',np.round(w,3).tolist());print('평균 예측 %.3f'%p.mean())
# 선수별(리그 시즌 단위)
P=collections.defaultdict(lambda:{'n':0,'k':0,'e':0.,'v':0.,'pos':collections.Counter(),'nm':''})
for r,pp in zip(R,p):
  o=P[(r[1],r[2])];o['n']+=1;o['k']+=r[16];o['e']+=pp;o['v']+=pp*(1-pp);o['pos'][r[4]]+=1;o['nm']=r[3]
S=[(o['nm'],o['pos'].most_common(1)[0][0],o['n'],o['k']/o['n'],o['e']/o['n'],(o['k']-o['e'])/o['n'],o['v']/o['n']**2) for o in P.values() if o['n']>=600]
res=np.array([s[5] for s in S]);sv=np.array([s[6] for s in S])
print('선수 %d명(600패스+). 실제-기대 잔차 SD %.4f, 표본오차 SD %.4f → 실력 SD 추정 %.4f'%(len(S),res.std(),np.sqrt(sv.mean()),np.sqrt(max(0,res.var()-sv.mean()))))
raw=np.array([s[3] for s in S]);print('원 성공률 분포 p5 %.3f p25 %.3f p50 %.3f p75 %.3f p95 %.3f max %.3f'%tuple(np.percentile(raw,[5,25,50,75,95,100])))
print('잔차 분포 p5 %.3f p50 %.3f p95 %.3f max %.3f'%tuple(np.percentile(res,[5,50,95,100])))
S.sort(key=lambda s:-s[5]);print('잔차 상위');[print('  %-28s %-24s n=%5d 실제 %.3f 기대 %.3f %+.3f'%s[:6]) for s in S[:12]]
print('잔차 하위');[print('  %-28s %-24s n=%5d 실제 %.3f 기대 %.3f %+.3f'%s[:6]) for s in S[-8:]]
S.sort(key=lambda s:-s[3]);print('원 성공률 상위');[print('  %-28s %-24s n=%5d 실제 %.3f 기대 %.3f %+.3f'%s[:6]) for s in S[:10]]
# 포지션 그룹별
G=collections.defaultdict(list)
for s in S:
  ps=s[1];g='CB' if 'Center Back' in ps else 'FB' if ('Back' in ps or 'Wing Back' in ps) else 'DM' if 'Defensive' in ps else 'CM' if 'Center Midfield' in ps else 'AM/W' if ('Attacking' in ps or 'Wing' in ps or 'Midfield' in ps) else 'ST' if 'Forward' in ps or 'Striker' in ps else 'GK' if 'Goalkeeper' in ps else ps
  G[g].append(s)
for g,v in G.items():print('  %-5s n=%3d 원 %.3f 기대 %.3f 잔차SD %.3f'%(g,len(v),np.mean([s[3] for s in v]),np.mean([s[4] for s in v]),np.std([s[5] for s in v])))
