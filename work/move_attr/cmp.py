# 게임 측정(runpl 결과) vs PL 실측 선수 단위 비교
import json,sys,glob,numpy as np,collections
def load(pfx):
    R={}
    for f in glob.glob(pfx+'_*.json'):
        for id,r in json.load(open(f)).items():
            o=R.setdefault(id,{'g':r['g'],'pace':r['pace'],'sta':r['sta'],'n':0,'min':0,'d':0,'hs':0,'sp':0,'n7':0,'v1':[],'vp':[]})
            for k in ['n','min','d','hs','sp','n7']: o[k]+=r[k]
            o['v1']+=r['v1']; o['vp']+=r['vp']
    return R
R=load(sys.argv[1])
real={str(r['id']):r for r in json.load(open('pl_matched.json'))}
rows=[]
for id,o in R.items():
    if o['g']=='GK' or o['min']<300: continue
    o['d90']=o['d']/o['min']*90/1000; o['hs90']=o['hs']/o['min']*90; o['sp90']=o['sp']/o['min']*90; o['n790']=o['n7']/o['min']*90
    o['vmed']=np.median(o['v1'])*3.6 if o['v1'] else None; o['vmax']=max(o['v1'])*3.6 if o['v1'] else None
    rows.append((id,o))
pg=collections.defaultdict(list)
for id,o in rows: pg[o['g']].append(o)
print('pos  n   d90   hs90  sp90  n7/90  med-match-top  season-top(1s avg)')
for g in ['CB','FB','DM','CM','AM','W','ST']:
    L=pg[g]
    if not L: continue
    f=lambda k:np.mean([o[k] for o in L if o[k] is not None])
    print(f"{g:3s} {len(L):3d} {f('d90'):5.2f} {f('hs90'):5.0f} {f('sp90'):5.0f} {f('n790'):5.1f} {f('vmed'):6.1f} {f('vmax'):6.1f}")
both=[(o,real[id]) for id,o in rows if id in real and real[id]['g']!='GK']
print('matched',len(both))
def c(a,b): a=np.array(a,float);b=np.array(b,float);ok=~(np.isnan(a)|np.isnan(b));return np.corrcoef(a[ok],b[ok])[0,1]
# within-position (demeaned) correlation
def wp(kg,kr):
    xs=[];ys=[]
    for g in pg:
        B=[(o[kg],r[kr]) for o,r in both if o['g']==g and o[kg] is not None and r[kr] is not None]
        if len(B)<5: continue
        a=np.array(B,float); a-=a.mean(0); xs+=list(a[:,0]); ys+=list(a[:,1])
    return c(xs,ys)
print('within-pos corr  game d90 vs real d90: %.2f'%wp('d90','d90'))
print('within-pos corr  game sp90 vs real sprints90: %.2f'%wp('n790','s90'))
print('corr game season top vs real top: %.2f'%c([o['vmax'] or np.nan for o,r in both],[r['ts'] or np.nan for o,r in both]))
print('mean game season top %.1f real %.1f'%(np.nanmean([o['vmax'] or np.nan for o,r in both]),np.nanmean([r['ts'] or np.nan for o,r in both])))
print('real d90 by pos', {g:round(np.mean([r['d90'] for o,r in both if o['g']==g]),2) for g in pg})
