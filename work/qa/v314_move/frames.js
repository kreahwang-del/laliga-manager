// v314 중계 프레임 이상 점검: 재시작 대기 시간(종류별), 공 살아있는 시간, 순간이동, 골키퍼 위치, 대형(길이·폭·수비 라인 흩어짐), 공 근처 무인 상태
// 사용: NODE_PATH=$(npm root -g) HTML=… N=10 K0=0 SEED=4243 OUT=… [CFG='{"mvOn":1}'] node frames.js
const {chromium}=require('playwright');
const HTML=process.env.HTML,N=+(process.env.N||10),SEED=+(process.env.SEED||4243),K0=+(process.env.K0||0),OUT=process.env.OUT;
const CFGO=process.env.CFG?JSON.parse(process.env.CFG):null;
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.route(/tmssl|transfermarkt|googleapis|gstatic|githubusercontent|google/,r=>r.abort());await pg.goto('file://'+HTML,{waitUntil:'domcontentloaded'});await pg.waitForTimeout(1500);
const out=await pg.evaluate(([N,SEED,K0,CFGO])=>{let x=SEED;Math.random=()=>{x=(x*16807)%2147483647;return x/2147483647};
 UI.mode='club';UI.nm='t';startGame(LIGA[0]);goUnemployed('t',0);save=()=>{};
 const cm0=E4.createMatch;E4.createMatch=(H,A,o)=>{o=o||{};o.possLog=true;if(CFGO)o.cfg=Object.assign({},o.cfg||{},CFGO);return cm0(H,A,o)};
 const all=CLUBS.filter(c=>c&&['ES','EN','DE','IT','FR'].includes(c.lg));const n=all.length;const R=[];
 for(let k=K0;k<K0+N;k++){const h=all[(k*11+3)%n],a=all[(k*17+8)%n];if(h===a)continue;x=(SEED+k*7919)%2147483647||1;
  const H=teamFor(h.i),A=teamFor(a.i);const gOf={},sOf={};[H,A].forEach((T,s)=>(T.xi||[]).concat(T.bench||[]).forEach(p=>{if(p){gOf[p.id]=p.g;sOf[p.id]=s}}));
  const m=runMatch(H,A,{record:true});const st=m.st;
  const o={k,nF:0,tEnd:0,rsT:0,rsEp:{},rsMax:0,rsLong:[],jumps:0,jumpEx:[],gkFar:0,gkMax:0,gkFarEx:[],len:[],wid:[],dl:[],lenBig:0,emptyBall:0,still:0,openF:0};
  let L={},rs0=null,rk=null,lastT=0;
  const proc=f=>{o.nF++;o.tEnd=f.t;const P={};for(const id in f.p){let [px,py]=f.p[id];if(f.h2){px=105-px;py=68-py}P[id]=[px,py]}
   let bx=f.b[0],by=f.b[1];if(f.h2){bx=105-bx;by=68-by}
   // 재시작 에피소드
   if(f.rs){if(rs0==null){rs0=f.t;rk=f.rk}}else if(rs0!=null){const d=f.t-rs0;const e=o.rsEp[rk]||(o.rsEp[rk]={n:0,t:0,max:0});e.n++;e.t+=d;if(d>e.max)e.max=d;o.rsT+=d;if(d>o.rsMax)o.rsMax=d;if(d>=20)o.rsLong.push([rk,+rs0.toFixed(0),+d.toFixed(1)]);rs0=null}
   // 순간이동
   for(const id in P){const l=L[id];if(l){const dt=f.t-l[2];const d=Math.hypot(P[id][0]-l[0],P[id][1]-l[1]);if(dt>0&&dt<=.55&&d/dt>10.5){o.jumps++;if(o.jumpEx.length<8)o.jumpEx.push([gOf[id],+f.t.toFixed(1),+d.toFixed(1),f.rs?1:0,f.rk||''])}}L[id]=[P[id][0],P[id][1],f.t]}
   if(f.rs)return;o.openF++;
   // 골키퍼: 자기 골문(팀0 x=0, 팀1 x=105)에서 거리
   for(const id in P){if(gOf[id]!=='GK')continue;const gx=sOf[id]===0?0:105;const d=Math.hypot(P[id][0]-gx,P[id][1]-34);if(d>o.gkMax)o.gkMax=d;if(d>30){o.gkFar++;if(o.gkFarEx.length<5)o.gkFarEx.push([+f.t.toFixed(0),+d.toFixed(1),+bx.toFixed(0)])}}
   // 대형: 팀별 필드 선수 길이·폭, 뒤 4명 가로 라인 흩어짐(x 표준편차)
   for(const s of [0,1]){const X=[],Y=[];for(const id in P)if(sOf[id]===s&&gOf[id]!=='GK'){X.push(P[id][0]);Y.push(P[id][1])}if(X.length<8)continue;
    const len=Math.max(...X)-Math.min(...X),wid=Math.max(...Y)-Math.min(...Y);o.len.push(len);o.wid.push(wid);if(len>65)o.lenBig++;
    const D=[];for(const id in P)if(sOf[id]===s&&(gOf[id]==='CB'||gOf[id]==='FB'))D.push(P[id][0]);if(D.length>=3){const mu=D.reduce((a,b)=>a+b,0)/D.length;o.dl.push(Math.sqrt(D.reduce((a,b)=>a+(b-mu)**2,0)/D.length))}}
   // 공 주변 8m 안에 아무도 없는 시간(루즈볼 방치) — 공이 날아가는 중이 아닐 때(o=null, b[2]<.5)
   if(f.o==null&&f.b[2]<.5){let nd=99;for(const id in P){const d=Math.hypot(P[id][0]-bx,P[id][1]-by);if(d<nd)nd=d}if(nd>8)o.emptyBall++}};
  while(!m.done){m.step();for(const f of st.frames)proc(f)}
  const q=(A,p)=>{const s=A.slice().sort((a,b)=>a-b);return +s[Math.floor(s.length*p)].toFixed(1)};
  R.push({k,sc:st.sc.slice(),tEnd:+(o.tEnd/60).toFixed(1),inPlay:+((o.tEnd-o.rsT)/60).toFixed(1),rsMin:+(o.rsT/60).toFixed(1),rsMax:+o.rsMax.toFixed(1),rsEp:Object.fromEntries(Object.entries(o.rsEp).map(([k2,e])=>[k2,[e.n,+(e.t/e.n).toFixed(1),+e.max.toFixed(1)]])),rsLong:o.rsLong.slice(0,6),
   jumps:o.jumps,jumpEx:o.jumpEx,gkFarSec:o.gkFar/2,gkMax:+o.gkMax.toFixed(1),gkFarEx:o.gkFarEx,len:[q(o.len,.5),q(o.len,.95)],wid:[q(o.wid,.5),q(o.wid,.95)],lenBig:+(o.lenBig/(2*o.openF)*100).toFixed(2),dl:[q(o.dl,.5),q(o.dl,.95)],emptyBallSec:o.emptyBall/2})}
 return R},[N,SEED,K0,CFGO]);
require('fs').writeFileSync(OUT,JSON.stringify(out,null,1));console.error('done',out.length,errs.slice(0,3));await b.close();process.exit(0)})();
