// v314 선수 이동 현실화 QA 하네스: AI끼리 5대 리그 경기 → 경기 결과 지표 + 선수별 이동 지표 + 재현 해시
// 사용: NODE_PATH=$(npm root -g) HTML=/tmp/qa_base.html N=100 K0=0 SEED=4243 OUT=/tmp/x.json [CFG='{"mvOn":0}'] node run.js
//  - 경기 k마다 Math.random 재시드: x=(SEED+k*7919)%2147483647 (총괄 시드 21·31 계열과 겹치지 않게 QA 전용 4243)
//  - 대진: 5대 리그(ES·EN·DE·IT·FR) 클럽 목록 all에서 홈 all[(k*11+3)%n], 원정 all[(k*17+8)%n] (r271reg의 7·13 대진과 다름)
//  - CFG: 엔진 CFG 덮어쓰기(JSON). E4.createMatch를 감싸 opt.cfg에 병합 → 기능 스위치 끔/켬 비교용
//  - 프레임: runMatch(H,A,{record:true}) 후 매 m.step() 뒤 m.st.frames(스텝마다 초기화)를 바로 흘려서 처리(메모리 절약)
const {chromium}=require('playwright');
const HTML=process.env.HTML,N=+(process.env.N||100),SEED=+(process.env.SEED||4243),K0=+(process.env.K0||0),OUT=process.env.OUT;
const CFGO=process.env.CFG?JSON.parse(process.env.CFG):null;
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.route(/tmssl|transfermarkt|googleapis|gstatic|githubusercontent|google/,r=>r.abort());await pg.goto('file://'+HTML,{waitUntil:'domcontentloaded'});await pg.waitForTimeout(1500);
const t0=Date.now();
const out=await pg.evaluate(([N,SEED,K0,CFGO])=>{let x=SEED;Math.random=()=>{x=(x*16807)%2147483647;return x/2147483647};
 UI.mode='club';UI.nm='t';startGame(LIGA[0]);goUnemployed('t',0);save=()=>{};
 const cm0=E4.createMatch;E4.createMatch=(H,A,o)=>{o=o||{};o.possLog=true;o.shotLog=true;if(CFGO)o.cfg=Object.assign({},o.cfg||{},CFGO);return cm0(H,A,o)};
 const all=CLUBS.filter(c=>c&&['ES','EN','DE','IT','FR'].includes(c.lg));const n=all.length;const R=[];
 const hs=(h,s)=>{for(let i=0;i<s.length;i++)h=(Math.imul(h,31)+s.charCodeAt(i))|0;return h};
 const BAND=v=>v<2?0:v<4?1:v<5.5?2:v<7?3:4;
 for(let k=K0;k<K0+N;k++){const h=all[(k*11+3)%n],a=all[(k*17+8)%n];if(h===a)continue;x=(SEED+k*7919)%2147483647||1;
  const H=teamFor(h.i),A=teamFor(a.i);const gOf={},sOf={},paOf={};[H,A].forEach((T,s)=>(T.xi||[]).concat(T.bench||[]).forEach(p=>{if(p){gOf[p.id]=p.g;sOf[p.id]=s;paOf[p.id]=p.pace}}));
  const m=runMatch(H,A,{record:true});const st=m.st;
  const L={},PL={};let hP=0,nF=0,jumps=0;
  const pl=id=>PL[id]||(PL[id]={t0:null,t1:0,d:0,bt:[0,0,0,0,0],bd:[0,0,0,0,0],rsD:0,rsT:0,rsH:0,acc6:0,lv:null,ipD:0,opD:0,blk:[0,0,0,0,0,0],spr1:0,spr2:0,run:0,vmax:0});
  const proc=f=>{nF++;const ps=f.ps;const rs=f.rs;
   for(const id in f.p){let [px,py]=f.p[id];hP=hs(hP,id+':'+px+','+py);if(f.h2){px=105-px;py=68-py}
    const P=pl(id);if(P.t0==null)P.t0=f.t;P.t1=f.t;const l=L[id];L[id]=[px,py,f.t];
    if(!l)continue;const dt=f.t-l[2];if(!(dt>0&&dt<=.55)){P.run=0;P.lv=null;continue}
    const d=Math.hypot(px-l[0],py-l[1]),v=d/dt;if(v>10.5){jumps++;P.run=0;P.lv=null;continue}if(P.lv!=null&&v-P.lv>=3)P.acc6++;P.lv=v;
    const bi=BAND(v);P.bt[bi]+=dt;P.bd[bi]+=d;P.d+=d;if(v>P.vmax)P.vmax=v;
    if(rs){P.rsD+=d;P.rsT+=dt;if(v>=5.5)P.rsH+=d}else if(ps===sOf[id])P.ipD+=d;else P.opD+=d;
    P.blk[Math.min(5,Math.floor(f.t/900))]+=d;
    if(v>=7){P.run++;if(P.run===1)P.spr1++;if(P.run===2)P.spr2++}else P.run=0}
   hP=hs(hP,'b'+f.b.join(','))};
  while(!m.done){m.step();const F=st.frames;for(let i=0;i<F.length;i++)proc(F[i])}
  let hE=0;for(const e of st.ev)hE=hs(hE,[e.t,e.m,e.s,e.p||'',e.type||''].join('|'));
  const ev=st.ev,cnt=(t,s)=>ev.filter(e=>e.t===t&&e.s===s).length;
  const prs=[0,1].map(()=>({tk:0,tkw:0,it:0}));for(const id in st.pr){const s=sOf[id];if(s==null)continue;const q=st.pr[id];prs[s].tk+=q.ta||0;prs[s].tkw+=q.tkw||0;prs[s].it+=q.it||0}
  const reg=[0,0],regH=[0,0];for(const [s,bx,how] of (st.pl2||[])){if(how==='regain'||how==='second'){reg[s]++;if(bx>=70)regH[s]++}}
  const fat=[0,1].map(s=>{const v=Object.entries(st.fatigue[s]);return +(v.reduce((a,[,y])=>a+y,0)/Math.max(1,v.length)).toFixed(1)});
  const mv=[];for(const id in PL){const P=PL[id];const mins=(P.t1-P.t0)/60;mv.push({g:gOf[id]||'?',s:sOf[id],min:+mins.toFixed(1),d:Math.round(P.d),bt:P.bt.map(v=>Math.round(v)),bd:P.bd.map(v=>Math.round(v)),rsD:Math.round(P.rsD),rsT:Math.round(P.rsT),rsH:Math.round(P.rsH),acc6:P.acc6,pa:paOf[id],fe:+((st.fatigue[sOf[id]]||{})[id]||0).toFixed(1),ipD:Math.round(P.ipD),opD:Math.round(P.opD),blk:P.blk.map(v=>Math.round(v)),spr1:P.spr1,spr2:P.spr2,vmax:+P.vmax.toFixed(2)})}
  R.push({k,db:st.dbg?{cN:st.dbg.cN||0,cLen:+(st.dbg.cLen||0).toFixed(1),cLenD:+(st.dbg.cLenD||0).toFixed(1),drK:st.dbg.drK||0,ds:Object.fromEntries(Object.entries(st.dbg).filter(([k])=>k.startsWith('ds_')))}:null,ti:[H,A].map(T=>(T.ti||[])[5]),pre:[H.preset,A.preset],h:h.i,a:a.i,hl:h.lg,hr:h.rep,ar:a.rep,hp:H.preset,ap:A.preset,sc:[st.sc[0],st.sc[1]],xg:[+st.xg[0].toFixed(3),+st.xg[1].toFixed(3)],sh:st.sh.slice(),sot:st.sot.slice(),pos:st.pos.slice(),
   fo:st.fouls.slice(),yc:[cnt('yellow',0),cnt('yellow',1)],rc:[cnt('red',0),cnt('red',1)],cor:st.corner.slice(),off:st.off.slice(),pass:st.pass.map(q=>q.slice()),prs,reg,regH,
   gs:ev.filter(e=>e.t==='goal').map(e=>({s:e.s,m:e.m,ty:e.type})),subs:st.subs.map(L=>L.map(q=>q.m)),fat,hE,hP,nF,jumps,cr:st.cross.slice(),shl:(st.shl||[]).map(e=>[e[2],(e[0]>88.5&&Math.abs(e[1]-34)<20.16)?1:0,(e[0]<85&&!['fk','pen','header'].includes(e[2]))?1:0,e[10]==='goal'?'g':e[10]==='block'?'b':'o']),mv})}
 return R},[N,SEED,K0,CFGO]);
require('fs').writeFileSync(OUT,JSON.stringify(out));console.error('done',out.length,'matches',((Date.now()-t0)/1000).toFixed(0)+'s',errs.length?errs.slice(0,3):'');await b.close();process.exit(0)})();
