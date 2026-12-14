// ================= 데이터 =================
const A=G.attrs;
const CLUBS=G.clubs.map(c=>({i:c[0],name:c[1],short:c[2],lg:c[3],rev:c[4],budget:c[5],wageCap:c[6],rep:c[7],revSrc:c[8],tend:c[9],tm:c[10]||null}));
/* v316 활동량 추정(실측 자료가 없는 선수·새로 생기는 선수). 근거(PL 2025-26 343명, 팀 효과 제거 후 같은 포지션 안 90분당 거리): 게임 능력치·EA FC 체력·끈질김 플레이스타일 모두 상관 |r|<0.2, 교차검증으로 쓸 만한 건 '팀 안에서 잘하는 선수일수록 덜 뜀'(OVR −0.28σ/6점)·나이(−0.1σ/4세)·체력(−0.05σ) 정도(r≈0.23). → 예측분 + 선수 id 기반 고정 편차(실측 분포 폭 맞춤, sd 0.8σ). 1σ = 활동량 3점 */
function workOf(p,cmo){if(!p)return 10;let h=(+p.id||0)*2654435761>>>0;h=(h^(h>>>13))*1274126177>>>0;const u1=((h%1000)+.5)/1000;h=(h^(h>>>11))*2246822519>>>0;const u2=((h%1000)+.5)/1000;const nz=Math.sqrt(-2*Math.log(u1))*Math.cos(2*Math.PI*u2);
  const age=p.dob?2026-(+String(p.dob).slice(0,4)):27;const z=-.28*((p.ovr||70)-(cmo??p.ovr??70))/6-.05*((p.stamina??12)-12)/3-.095*(age-27)/4+.8*nz;return Math.max(1,Math.min(20,Math.round(10.5+3*z)))}
/* 드리블 유형(포지션과 별개인 선수 항목): S 스피드 돌파·K 개인기·C 볼 운반·T 턴·P 볼 키핑. [유형, 단계 1~3, 추정 여부]. 없으면 null('-').
   근거(특성·성향)가 있으면 그대로, 없으면 드리블이 같은 포지션 상위 30% 안일 때만 능력치 모양으로 추정. 단계: 상위 10%+근거 2개↑ 3, 상위 30%+근거 또는 상위 10% 2, 그 외 1. 21세 이하·유스는 최대 2(상위 10%), 보통 1 */
const DSN={S:'스피드 돌파',K:'개인기',C:'볼 운반',T:'턴',P:'볼 키핑'};
const DSD={S:'열린 공간에서 공을 길게 치고 속도로 벗김',K:'좁은 공간 1대1에서 개인기로 벗김',C:'돌파보다 빈 공간으로 공을 몰고 전진',T:'등지고 받아 돌아서며 압박을 벗어남',P:'몸으로 버티며 압박 속에서 공을 지킴'};
let DSPC=null;
function dsPc(){if(DSPC)return DSPC;const by={};for(const id in BASE){const p=BASE[id];if(p.g==='GK'||p.gen)continue;(by[p.g]=by[p.g]||[]).push(p.drib??10)}DSPC={};for(const g in by){const v=by[g].sort((a,b)=>a-b),q=f=>v[Math.min(v.length-1,Math.floor(v.length*f))];DSPC[g]=[q(.5),q(.7),q(.9)]}return DSPC}
function dsOf(p,young){if(!p||p.g==='GK')return null;const th=dsPc()[p.g]||dsPc().CM||[11,13,15];const d=p.drib??10,pa=p.pace??10,z=x=>((x??10)-12)/3;
  const tr=(p.pst&&p.pst[2])||[],hb=p.hab;const ev={S:0,K:0,C:0,T:0,P:0};let n=0;const dr=k=>{ev[pa>=14?'S':'K']+=k;n+=k};
  if(tr.includes('드리블 장인'))dr(2);if(tr.includes('드리블 돌파'))dr(1);if(tr.includes('방향 전환')){ev.T++;n++}if(tr.includes('볼 운반')){ev.C++;n++}
  const wide=p.g==='W'||p.g==='ST';if(hb){if(hb[0]>=1.4)dr(hb[0]>=1.8?2:1);if(hb[5]>=1.4){const k=hb[5]>=1.8?2:1;if(wide)dr(k);else{ev.C+=k;n+=k}}}if(tr.includes('볼 운반')&&wide){ev.C--;dr(1);n--}
  const pc=d>=th[2]?3:d>=th[1]?2:d>=th[0]?1:0;if(young!==2){if(!n&&(pc<2||d<14))return null;if(n&&(pc<1||d<11)&&!young)return null}
  const g=p.g,mid=['DM','CM','AM'].includes(g);let h=(+p.id||7)*2654435761>>>0;h=(h^(h>>>15))*2246822519>>>0;
  const sc={S:z(d)+z(pa)*1.2,K:z(d)*1.3+.4*(z(d)-z(pa)),C:z(d)+z(p.pass)+(mid?.5:g==='CB'||g==='FB'?0:-.8),T:z(d)+z(p.comp)+(mid||g==='ST'?.4:-.6),P:z(d)*.6+z(p.str)*1.4+(g==='ST'||g==='DM'||g==='CM'?.2:-.6)};
  let best=null,bv=-1e9;for(const k in sc){const v=sc[k]+ev[k]*1.5+((h>>>(k.charCodeAt(0)%16))%100)/1000;if(v>bv){bv=v;best=k}}
  let lv=!n?(pc>=3?2:1):pc>=3?(n>=2?3:2):(pc>=2?2:1);if(young)lv=Math.min(lv,pc>=3?2:1);return [best,lv,n?0:1]}
const BASE={};
G.players.forEach(r=>{const p={id:r[0],name:r[1],club:r[2],g:r[3],sub:r[4],dob:r[5],nat:r[6],nat2:(G.nat2&&G.nat2[r[0]])||null,foot:r[7],h:r[8],ovr:r[9],pa:r[10],val:r[12],hi:r[13],cEnd:r[14],wage:r[15],clause:r[16],inj:r[17],pro:r[18],gt:r[19],est:r[20],tend:r[21],attSh:r[22],pos2:r[23]||null,img:r[26]||null,hab:(G.tend&&G.tend[r[0]])||null,pst:(G.pst&&G.pst[r[0]])||null,dh:(G.dtend&&G.dtend[r[0]])||null};if(r[24]){[p.wf,p.str,p.comp,p.fk,p.pen,p.hg]=r[24]};if(r[25])p.hist=r[25];
  A.forEach((k,j)=>p[k]=r[11][j]);
  // 세부 포지션 정보가 없는 선수는 실제 출전 기록의 주 포지션으로 보정
  if(!p.sub&&p.pos2){const top=Object.entries(p.pos2.n).sort((a,b)=>b[1]-a[1])[0];if(top&&top[1]>=10){const [g,sd]=top[0].split('-');if(g!=='GK'&&p.g!=='GK'){p.g=g;p.sub=sd==='L'?'Left':sd==='R'?'Right':''}}}
  BASE[p.id]=p;});
{/* v316 활동량(work)·최고 속도 보정(tsO): 실측(PL 2025-26) 선수는 data/G/mvx.json, 그 밖은 workOf 추정(wEst=1, 화면에 '추정') */const cm={},cn={};for(const id in BASE){const p=BASE[id];cm[p.club]=(cm[p.club]||0)+(p.ovr||70);cn[p.club]=(cn[p.club]||0)+1}for(const id in BASE){const p=BASE[id];const mx=G.mvx&&G.mvx[id];if(mx){p.work=mx[0];if(mx[1])p.tsO=mx[1]/10}else{p.work=workOf(p,cn[p.club]?cm[p.club]/cn[p.club]:p.ovr);p.wEst=1}}}
{/* 드리블 유형 배정 */for(const id in BASE){const p=BASE[id];const ag=p.dob?2026-(+String(p.dob).slice(0,4)):25;p.ds=dsOf(p,ag<=21)}}
const LGN=Object.assign({ES:'라리가',EN:'프리미어리그',IT:'세리에A',DE:'분데스리가',FR:'리그1'},G.leagues||{});const LG5=new Set(['ES','EN','IT','DE','FR']);
const COLORS={'Barcelona':['#A50044','#004D98'],'Real Madrid':['#E6E9EE','#FEBE10','#1a1a1a'],'Atlético Madrid':['#CB3524','#272E61'],'Athletic Club':['#EE2523','#FFFFFF'],'Real Sociedad':['#0067B1','#FFFFFF'],'Villarreal':['#FFE667','#005187','#1a1a1a'],'Real Betis':['#0BB363','#FFFFFF'],'Sevilla':['#FFFFFF','#D81E05','#1a1a1a'],'Valencia':['#FFFFFF','#EE3524','#1a1a1a']};
function clubCol(c){const n=CLUBS[c].name;if(COLORS[n])return COLORS[n];let h=0;for(const ch of n)h=(h*31+ch.charCodeAt(0))%360;return [`hsl(${h} 55% 38%)`,`hsl(${(h+40)%360} 45% 22%)`]}
const LIGA=CLUBS.filter(c=>c.lg==='ES').map(c=>c.i);
const FA=-1;
