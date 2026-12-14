# 활동량(work)·최고 속도 보정(tsO) 데이터 → src/data/G/mvx.json  {id:[work, tsO*10]}
# 1) 실측(PL 2025-26 FotMob): work = 10.5 + 3 × (같은 포지션 안 90분당 거리 z, 팀 효과 축소 제거), 600분 미만 제외
#    tsO = 실측 시즌 최고 속도 − (27.9 + 0.48 × 속도 능력치), 출전 시간으로 축소(1,500분 이상 100%)
# 2) EA 데이터(있으면): ea_work.json {id:work}  — 실측 없는 선수만
import json,collections,numpy as np,os
P={p[0]:p for p in json.load(open('src/data/G/players.json'))}
A=json.load(open('src/data/G/attrs.json'));PI=A.index('pace')
d=[r for r in json.load(open('work/move_attr/pl_matched.json')) if r['g']!='GK']
pos=collections.defaultdict(list)
for r in d: pos[r['g']].append(r['d90'])
pm={g:np.mean(v) for g,v in pos.items()}; ps={g:np.std(v) for g,v in pos.items()}
tm=collections.defaultdict(list)
for r in d: tm[r['tm']].append((r['d90']-pm[r['g']])/ps[r['g']])
te={t:np.mean(v)*len(v)/(len(v)+5) for t,v in tm.items()}
out={}
for r in d:
    z=(r['d90']-pm[r['g']])/ps[r['g']]-te[r['tm']]
    w=min(1,r['min']/1500)
    z*=0.6+0.4*w   # 출전 적으면 평균 쪽으로
    work=int(max(1,min(20,round(10.5+3*z))))
    pace=P[r['id']][11][PI]
    tsO=0
    if r['ts']: tsO=round((r['ts']-(27.9+0.48*pace))*w,1)
    out[str(r['id'])]=[work,int(round(tsO*10))]
ea='work/move_attr/ea_work.json'
if os.path.exists(ea):
    for k,v in json.load(open(ea)).items():
        if k not in out: out[k]=[v,0]
json.dump(out,open('src/data/G/mvx.json','w'),separators=(',',':'))
ws=[v[0] for v in out.values()]; to=[v[1]/10 for v in out.values()]
print(len(out),'work mean %.2f sd %.2f'%(np.mean(ws),np.std(ws)),'tsO mean %.2f sd %.2f'%(np.mean(to),np.std(to)))
print(sorted([(v[0],P[int(k)][1]) for k,v in out.items()])[-8:], sorted([(v[0],P[int(k)][1]) for k,v in out.items()])[:8])
