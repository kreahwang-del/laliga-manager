import json,sys,glob,os,math,collections
sys.path.insert(0,'/home/claude/work/s360/py')
from posgrp import grp
R='/home/claude/work/s360/raw'
out=open('/home/claude/work/s360/p360.jsonl','w')
for ef in glob.glob(R+'/e_*.json'):
    mid=ef.split('_')[-1][:-5];tf=R+f'/t_{mid}.json'
    if not os.path.exists(tf):continue
    fr={t['event_uuid']:t['freeze_frame'] for t in json.load(open(tf))}
    for e in json.load(open(ef)):
        if e['type']['name']!='Pass':continue
        p=e['pass']
        if p.get('type',{}).get('name') in ('Corner','Free Kick','Throw-in','Goal Kick','Kick Off'):continue
        if p.get('cross'):continue
        if (p.get('body_part') or {}).get('name')=='Head':continue
        oc=(p.get('outcome') or {}).get('name')
        if oc in ('Unknown','Injury Clearance'):continue
        g=grp(e.get('position',{}).get('name',''))
        if g in ('?','GK'):continue
        ff=fr.get(e['id'])
        if not ff:continue
        x,y=e['location'];ex,ey=p['end_location']
        S=105/120;T=68/80
        opp=[f['location'] for f in ff if not f['teammate'] and not f.get('keeper')]
        if len(opp)<3:continue
        od=min(math.hypot((o[0]-ex)*S,(o[1]-ey)*T) for o in opp)
        pd=min(math.hypot((o[0]-x)*S,(o[1]-y)*T) for o in opp)
        def seg(o):
            ax,ay=x*S,y*T;bx,by=ex*S,ey*T;px,py=o[0]*S,o[1]*T;vx,vy=bx-ax,by-ay;L2=vx*vx+vy*vy or 1;t=((px-ax)*vx+(py-ay)*vy)/L2
            if t<0.05 or t>0.95:return 99
            return math.hypot(ax+t*vx-px,ay+t*vy-py)
        ln=min([seg(o) for o in opp]+[99])
        out.write(json.dumps([g,round(x*S,1),round((ex-x)*S,1),round(p.get('length',0)*S,1),1 if e.get('under_pressure') else 0,round(od,2),round(pd,2),0 if oc else 1,(p.get('height') or {}).get('name','')[:1],round(min(ln,20),2),round((ey-y)*T,1)])+'\n')
