import json,sys,glob,os,math
sys.path.insert(0,'/home/claude/work/s360/py')
from posgrp import grp
R='/home/claude/work/s360/raw';S=105/120;T=68/80
out=open('/home/claude/work/s360/p360b.jsonl','w')
def ts(e):h,m,s=e['timestamp'].split(':');return int(h)*3600+int(m)*60+float(s)
for ef in glob.glob(R+'/e_*.json'):
    mid=ef.split('_')[-1][:-5];tf=R+f'/t_{mid}.json'
    if not os.path.exists(tf):continue
    fr={t['event_uuid']:t['freeze_frame'] for t in json.load(open(tf))}
    ev=json.load(open(ef));byid={e['id']:e for e in ev}
    last={}  # player -> (receipt event, incoming pass, carry len, carry vec)
    for e in ev:
        tn=e['type']['name'];pl=(e.get('player') or {}).get('id')
        if tn=='Ball Receipt*' and 'ball_receipt_outcome' not in e:
            inc=None
            for r in e.get('related_events',[]):
                q=byid.get(r)
                if q and q['type']['name']=='Pass':inc=q
            last[pl]=[e,inc,0.0,None]
        elif tn=='Carry' and pl in last:
            a=e['location'];b=e['carry']['end_location'];L=math.hypot((b[0]-a[0])*S,(b[1]-a[1])*T);last[pl][2]+=L
            if L>1:last[pl][3]=((b[0]-a[0])*S,(b[1]-a[1])*T)
        elif tn=='Pass':
            p=e['pass'];info=last.pop(pl,None)
            if p.get('type',{}).get('name') in ('Corner','Free Kick','Throw-in','Goal Kick','Kick Off'):continue
            if p.get('cross') or (p.get('body_part') or {}).get('name')=='Head':continue
            oc=(p.get('outcome') or {}).get('name')
            if oc in ('Unknown','Injury Clearance'):continue
            g=grp(e.get('position',{}).get('name',''))
            if g in ('?','GK'):continue
            ff=fr.get(e['id'])
            if not ff:continue
            x,y=e['location'];ex,ey=p['end_location']
            opp=[f['location'] for f in ff if not f['teammate'] and not f.get('keeper')]
            if len(opp)<3:continue
            od=min(math.hypot((o[0]-ex)*S,(o[1]-ey)*T) for o in opp);pd=min(math.hypot((o[0]-x)*S,(o[1]-y)*T) for o in opp)
            # goal-side opponent within 3m behind (between passer and attacked goal)
            gs=min([math.hypot((o[0]-x)*S,(o[1]-y)*T) for o in opp if o[0]>x]+[99])
            def seg(o):
                ax,ay=x*S,y*T;bx,by=ex*S,ey*T;px,py=o[0]*S,o[1]*T;vx,vy=bx-ax,by-ay;L2=vx*vx+vy*vy or 1;t=((px-ax)*vx+(py-ay)*vy)/L2
                if t<0.05 or t>0.95:return 99
                return math.hypot(ax+t*vx-px,ay+t*vy-py)
            ln=min([seg(o) for o in opp]+[99])
            # incoming direction & hold
            inc=None;hold=-1;cl=-1;cv=None
            if info:
                rc,ip,cl,cv=info;hold=round(ts(e)-ts(rc),2) if rc['period']==e['period'] else -1
                if ip:a=ip['location'];b=ip['pass']['end_location'];inc=((b[0]-a[0])*S,(b[1]-a[1])*T)
            outv=((ex-x)*S,(ey-y)*T)
            def cosang(u,v):
                nu=math.hypot(*u);nv=math.hypot(*v)
                return (u[0]*v[0]+u[1]*v[1])/(nu*nv) if nu>0.5 and nv>0.5 else None
            ci=cosang(inc,outv) if inc else None
            cc=cosang(cv,outv) if cv else None
            ft=1 if p.get('technique',{}) and 0 else 0
            out.write(json.dumps([g,round(x*S,1),round((ex-x)*S,1),round(p.get('length',0)*S,1),1 if e.get('under_pressure') else 0,round(od,2),round(pd,2),0 if oc else 1,(p.get('height') or {}).get('name','')[:1],round(min(ln,20),2),round((ey-y)*T,1),
              None if ci is None else round(ci,3),hold,round(cl,1),None if cc is None else round(cc,3),round(min(gs,99),2),round(inc[0],1) if inc else None])+'\n')
