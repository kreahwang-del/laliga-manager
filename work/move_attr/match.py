# PL 실측(FotMob 2025-26) ↔ 게임 DB 선수 매칭
import json,unicodedata,re,collections,sys
G='src/data/G/'
P=json.load(open(G+'players.json')); C=json.load(open(G+'clubs.json'))
clg={c[0]:c[3] for c in C}
def norm(s):
    s=s.replace('ı','i').replace('ø','o').replace('ł','l').replace('đ','d').replace('Ø','o')
    s=unicodedata.normalize('NFKD',s); s=''.join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r'[^a-z ]','',s.lower().replace('-',' ')).strip()
MAN={'James Milner':'Milner','Idrissa Gana Gueye':'Gueye','Alisson Becker':'Alisson','Hee-Chan Hwang':'Hwang','Lucas Paquetá':'Paqueta','Florentino':'Florentino','Valentín Castellanos':'Castellanos','Jadon Sancho':'Sancho','Max Kilman':'Kilman','Toti Gomes':'Toti','Djordje Petrović':'Petrovic','Pape Sarr':'Sarr','Valentino Livramento':'Livramento','Hannibal Mejbri':'Hannibal','Malick Diouf':'Diouf','Estêvão':'Estevao','Reinildo':'Reinildo','Gabriel':'Gabriel Magalhaes','André':'Andre','Sávio':'Savio','Michael Keane':'Michael Keane','Matthijs de Ligt':'Matthijs de Ligt'}
byn=collections.defaultdict(list)
for p in P: byn[norm(p[1])].append(p)
def find(name):
    n=norm(name); c=list(byn.get(n,[]))
    if not c:
        key=norm(MAN.get(name,name)).split()
        c=[p for p in P if all(k in norm(p[1]).split() for k in key)]
        if not c:
            parts=n.split()
            c=[p for p in P if norm(p[1]).split()[-1:]==parts[-1:] and (len(parts)==1 or norm(p[1])[:1]==n[:1])]
    if len(c)>1:
        c2=[p for p in c if clg.get(p[2])=='EN']
        if c2: c=c2
    if len(c)>1:
        c=sorted(c,key=lambda p:-p[9])[:1] if len(set(p[0] for p in c))>1 and name in MAN else c
    return c
rows=[l.rstrip('\n').split('|') for l in open('work/move_attr/raw/pl2526_phys.psv') if not l.startswith('#')]
out=[];miss=[]
for r in rows:
    c=find(r[0])
    if len(c)==1: out.append({'src':r[0],'tm':r[1],'fpos':r[2],'min':int(r[3]),'d90':float(r[4]),'s90':float(r[5]) if r[5] else None,'ts':float(r[6]) if r[6] else None,'id':c[0][0],'gname':c[0][1],'club':c[0][2],'lg':clg.get(c[0][2])})
    else: miss.append((r[0],[(p[1],clg.get(p[2])) for p in c][:4]))
json.dump(out,open('work/move_attr/pl_matched.json','w'),ensure_ascii=False,indent=0)
print(len(out),len(rows)); print(miss)
