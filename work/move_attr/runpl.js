// 선수 단위 이동 측정 하네스(활동량·최고 속도 대조용): 지정 리그 클럽끼리 AI 경기 → 선수 id별 분·거리·고속·질주·최고 속도(0.5초 평균, 1초 이동평균)
// 사용: NODE_PATH=$(npm root -g) HTML=/tmp/cur.html LG=EN N=100 K0=0 SEED=4243 OUT=x.json [CFG='{}'] node runpl.js
const {chromium}=require('playwright');
const HTML=process.env.HTML,N=+(process.env.N||100),SEED=+(process.env.SEED||4243),K0=+(process.env.K0||0),OUT=process.env.OUT,LG=(process.env.LG||'EN').split(',');
const CFGO=process.env.CFG?JSON.parse(process.env.CFG):null;
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.route(/tmssl|transfermarkt|googleapis|gstatic|githubusercontent|google/,r=>r.abort());await pg.goto('file://'+HTML,{waitUntil:'domcontentloaded'});await pg.waitForTimeout(1500);
const t0=Date.now();
const out=await pg.evaluate(([N,SEED,K0,CFGO,LG])=>{let x=SEED;Math.random=()=>{x=(x*16807)%2147483647;return x/2147483647};
 UI.mode='club';UI.nm='t';startGame(LIGA[0]);goUnemployed('t',0);save=()=>{};
 const cm0=E4.createMatch;E4.createMatch=(H,A,o)=>{o=o||{};if(CFGO)o.cfg=Object.assign({},o.cfg||{},CFGO);return cm0(H,A,o)};
 const all=CLUBS.filter(c=>c&&LG.includes(c.lg));const n=all.length;const R={};
 for(let k=K0;k<K0+N;k++){const h=all[(k*7+1)%n],a=all[(k*13+5)%n];if(h===a)continue;x=(SEED+k*7919)%2147483647||1;
  const H=teamFor(h.i),A=teamFor(a.i);const gOf={};[H,A].forEach(T=>(T.xi||[]).concat(T.bench||[]).forEach(p=>{if(p)gOf[p.id]=p}));
  const m=runMatch(H,A,{record:true});const st=m.st;const L={},PM={};
  const pl=id=>PM[id]||(PM[id]={t0:null,t1:0,d:0,hs:0,sp:0,n7:0,run:0,v1:0,vp:0,lv:null});
  const proc=f=>{for(const id in f.p){let [px,py]=f.p[id];if(f.h2){px=105-px;py=68-py}const P=pl(id);if(P.t0==null)P.t0=f.t;P.t1=f.t;const l=L[id];L[id]=[px,py,f.t];if(!l)continue;const dt=f.t-l[2];if(!(dt>0&&dt<=.55)){P.run=0;P.lv=null;continue}
   const d=Math.hypot(px-l[0],py-l[1]),v=d/dt;if(v>10.6){P.run=0;P.lv=null;continue}P.d+=d;if(v>=5.5)P.hs+=d;if(v>=7){P.sp+=d;P.run++;if(P.run===1)P.n7++}else P.run=0;if(P.lv!=null){const v1=(v+P.lv)/2;if(v1>P.v1)P.v1=v1}if(v>P.vp)P.vp=v;P.lv=v}};
  while(!m.done){m.step();const F=st.frames;for(let i=0;i<F.length;i++)proc(F[i])}
  for(const id in PM){const P=PM[id],p=gOf[id];if(!p)continue;const mins=(P.t1-P.t0)/60;if(mins<1)continue;const r=R[id]||(R[id]={g:p.g,pace:p.pace,sta:p.stamina,n:0,min:0,d:0,hs:0,sp:0,n7:0,v1:[],vp:[]});r.n++;r.min+=mins;r.d+=P.d;r.hs+=P.hs;r.sp+=P.sp;r.n7+=P.n7;if(mins>=60){r.v1.push(+P.v1.toFixed(2));r.vp.push(+P.vp.toFixed(2))}}}
 return R},[N,SEED,K0,CFGO,LG]);
require('fs').writeFileSync(OUT,JSON.stringify(out));console.error('done',Object.keys(out).length,'players',((Date.now()-t0)/1000).toFixed(0)+'s',errs.length?errs.slice(0,3):'');await b.close();process.exit(0)})();
