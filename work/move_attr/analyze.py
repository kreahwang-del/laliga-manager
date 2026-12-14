import json,numpy as np,collections
P={p[0]:p for p in json.load(open('src/data/G/players.json'))}
TEND=json.load(open('src/data/G/tend.json')); PST=json.load(open('src/data/G/pst.json'))
A=json.load(open('src/data/G/attrs.json'))
d=[r for r in json.load(open('work/move_attr/pl_matched.json')) if r['g']!='GK']
for r in d:
    p=P[r['id']]; r['at']=dict(zip(A,p[11])); r['age']=2026-int(p[5][:4]) if p[5] else 27; r['tend']=p[21]; r['hab']=TEND.get(str(r['id'])); r['pst']=PST.get(str(r['id'])); r['ovr']=p[9]
pos=collections.defaultdict(list)
for r in d: pos[r['g']].append(r['d90'])
pm={g:np.mean(v) for g,v in pos.items()}
print({g:(round(pm[g],2),len(pos[g]),round(np.std(pos[g]),2)) for g in pm})
for r in d: r['res']=r['d90']-pm[r['g']]
tm=collections.defaultdict(list)
for r in d: tm[r['tm']].append(r['res'])
# 팀 효과(축소): n/(n+5)
te={t:np.mean(v)*len(v)/(len(v)+5) for t,v in tm.items()}
print('team effect sd',round(np.std(list(te.values())),3))
for r in d: r['ires']=r['res']-te[r['tm']]
y=np.array([r['ires'] for r in d]); w=np.array([min(r['min'],2500)/2500 for r in d])
def corr(f,name):
    x=np.array([f(r) for r in d],float); ok=~np.isnan(x)
    c=np.corrcoef(x[ok],y[ok])[0,1]; print(f'{name:12s} r={c:+.2f} n={ok.sum()}')
for k in A[:10]: corr(lambda r,k=k:r['at'][k],k)
corr(lambda r:r['age'],'age'); corr(lambda r:r['ovr'],'ovr')

for i in range(6): corr(lambda r,i=i:r['hab'][i] if r['hab'] else np.nan,f'hab{i}')
corr(lambda r:r['s90'] or np.nan,'sprint90')
tr=collections.Counter(t for r in d if r['pst'] for t in r['pst'][2])
print(tr.most_common(40))
for t,_ in tr.most_common(40):
    corr(lambda r,t=t:1.0 if r['pst'] and t in r['pst'][2] else 0.0,'T:'+t)
json.dump(d,open('/tmp/d.json','w'),ensure_ascii=False)
