// 'GK가 필드 선수 대신 투입' 사건 찾기: 지정 k 경기(run.js와 같은 시드·대진·경로)에서 교체 사건 중 들어온 선수가 GK, 나간 선수가 필드 선수인 경우
// 사용: NODE_PATH=$(npm root -g) HTML=… KS=3,17,250 [SEED=4243] [CFG='{…}'] node gksub.js
const {chromium}=require('playwright');
const HTML=process.env.HTML,KS=(process.env.KS||'').split(',').filter(Boolean).map(Number),SEED=+(process.env.SEED||4243);const CFGO=process.env.CFG?JSON.parse(process.env.CFG):null;
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const pg=await b.newPage();
await pg.route(/tmssl|transfermarkt|googleapis|gstatic|githubusercontent|google/,r=>r.abort());await pg.goto('file://'+HTML,{waitUntil:'domcontentloaded'});await pg.waitForTimeout(1500);
console.log(JSON.stringify(await pg.evaluate(([KS,SEED,CFGO])=>{let x=SEED;Math.random=()=>{x=(x*16807)%2147483647;return x/2147483647};
 UI.mode='club';UI.nm='t';startGame(LIGA[0]);goUnemployed('t',0);save=()=>{};
 const cm0=E4.createMatch;E4.createMatch=(H,A,o)=>{o=o||{};o.possLog=true;if(CFGO)o.cfg=Object.assign({},o.cfg||{},CFGO);return cm0(H,A,o)};
 const all=CLUBS.filter(c=>c&&['ES','EN','DE','IT','FR'].includes(c.lg));const n=all.length;const R={};
 for(const k of KS){const h=all[(k*11+3)%n],a=all[(k*17+8)%n];if(h===a)continue;x=(SEED+k*7919)%2147483647||1;
  const H=teamFor(h.i),A=teamFor(a.i);const m=runMatch(H,A,{record:true});while(!m.done)m.step();
  R[k]=[];m.st.subs.forEach((L,s)=>L.forEach(q=>{if(q.inP&&q.inP.g==='GK'&&q.out&&q.out.g!=='GK')R[k].push({s,m:q.m,out:q.out.g,inP:'GK'})}))}
 return R},[KS,SEED,CFGO])));await b.close()})();
