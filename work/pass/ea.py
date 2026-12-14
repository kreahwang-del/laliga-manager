import json,glob,numpy as np,collections
P={};tp=[0,0]
for f in glob.glob('/tmp/pm_*.json'):
  d=json.load(open(f));tp[0]+=d['tp'][0];tp[1]+=d['tp'][1]
  for k,v in d['P'].items():
    o=P.setdefault(k,dict(v,pa=0,pc=0,tb=0,m=0));o['pa']+=v['pa'];o['pc']+=v['pc'];o['tb']+=v['tb'];o['m']+=v['m']
print('엔진 전체 성공률 %.3f (st.pass)'%(tp[0]/sum(tp)))
S=[o for o in P.values() if o['pa']>=250 and o['g']!='GK']
c=np.array([o['pc']/o['pa'] for o in S]);a=np.array([o['pass'] for o in S],float)
print('선수 %d명(250패스+) 원 성공률 p5 %.3f p25 %.3f p50 %.3f p75 %.3f p95 %.3f max %.3f'%((len(S),)+tuple(np.percentile(c,[5,25,50,75,95,100]))))
sv=np.mean([ (o['pc']/o['pa'])*(1-o['pc']/o['pa'])/o['pa'] for o in S]);print('원 SD %.4f 표본오차 %.4f'%(c.std(),np.sqrt(sv)))
b=np.polyfit(a,c,1);print('성공률 = %.4f*패스 + %.3f  (r=%.2f)'%(b[0],b[1],np.corrcoef(a,c)[0,1]))
for lo,hi in [(0,10),(10,12),(12,14),(14,16),(16,18),(18,21)]:
  v=[o for o in S if lo<=o['pass']<hi]
  if v:print('  패스 %2d-%2d n=%3d 성공률 %.3f'%(lo,hi,len(v),sum(o['pc'] for o in v)/sum(o['pa'] for o in v)))
G=collections.defaultdict(list)
for o in S:G[o['g']].append(o)
for g,v in G.items():
  cc=np.array([o['pc']/o['pa'] for o in v]);aa=np.array([o['pass'] for o in v],float)
  print('  %-3s n=%3d 원 %.3f SD %.3f 패스평균 %.1f r=%.2f 기울기 %.4f'%(g,len(v),cc.mean(),cc.std(),aa.mean(),np.corrcoef(aa,cc)[0,1] if len(v)>3 else 0,np.polyfit(aa,cc,1)[0] if len(v)>3 else 0))
S.sort(key=lambda o:-o['pc']/o['pa']);print('상위');[print('  %-22s %s 패스%2d n=%4d %.3f'%(o['n'],o['g'],o['pass'],o['pa'],o['pc']/o['pa'])) for o in S[:10]]
