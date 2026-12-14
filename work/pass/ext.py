# StatsBomb 공개 데이터(2015/16 5대 리그) 오픈플레이 패스 추출 → pass.jsonl 한 줄씩
# 사용: python3 ext.py RAWDIR OUT comp:season[,..] [N]
import json,sys,os,urllib.request,math
RAW,OUT=sys.argv[1],sys.argv[2];comps=[tuple(map(int,x.split(':'))) for x in sys.argv[3].split(',')];N=int(sys.argv[4]) if len(sys.argv)>4 else 9999
B='https://raw.githubusercontent.com/statsbomb/open-data/master/data/'
def get(path):
  fn=os.path.join(RAW,path.replace('/','_'))
  if not os.path.exists(fn):
    for i in range(4):
      try:urllib.request.urlretrieve(B+path,fn);break
      except Exception as e:
        if i==3:raise
  return fn
SETP={'Corner','Free Kick','Throw-in','Kick Off','Goal Kick'}
fo=open(OUT,'a')
for cid,sid in comps:
  ms=json.load(open(get(f'matches/{cid}/{sid}.json')))[:N]
  for m in ms:
    fn=get(f"events/{m['match_id']}.json");ev=json.load(open(fn));os.remove(fn)
    for i,e in enumerate(ev):
      if e['type']['name']!='Pass':continue
      p=e['pass'];tp=(p.get('type') or {}).get('name')
      if tp in SETP:continue
      out=(p.get('outcome') or {}).get('name')
      if out in('Injury Clearance','Unknown'):continue
      x,y=e['location'];ex,ey=p['end_location'][:2]
      # 실패 유형: 다음 3개 이벤트 안 상대 Interception → int, outcome Out → out, Offside → off, 그 외 → miss(받는 곳 경합·부정확)
      fk=None
      if out:
        if out=='Out':fk='out'
        elif out=='Pass Offside':fk='off'
        else:
          fk='miss'
          for f in ev[i+1:i+4]:
            if f['team']['id']!=e['team']['id'] and f['type']['name'] in('Interception','Block'):fk='int';break
      pos=(e.get('position') or {}).get('name','')
      fo.write(json.dumps([m['match_id'],cid,e['player']['id'],e['player']['name'],pos,round(x,1),round(y,1),round(ex,1),round(ey,1),round(p.get('length',0),1),(p.get('height') or {}).get('name','')[:1],1 if e.get('under_pressure') else 0,(p.get('technique') or {}).get('name','')[:2],1 if p.get('cross') else 0,1 if p.get('switch') else 0,(p.get('body_part') or {}).get('name','')[:1],0 if out else 1,fk],ensure_ascii=False)+'\n')
    fo.flush()
  print('done',cid,sid,len(ms),flush=True)
