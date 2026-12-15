// 선수별 패스 성공률 vs 패스 능력치 측정
const {chromium}=require('playwright');const HTML=process.env.HTML,N=+(process.env.N||100),K0=+(process.env.K0||0),OUT=process.env.OUT,PSET=+(process.env.PSET||0);const CFGO=process.env.CFG?JSON.parse(process.env.CFG):null;
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const pg=await b.newPage();
await pg.route(/tmssl|transfermarkt|googleapis|gstatic|githubusercontent|google/,r=>r.abort());await pg.goto('file://'+HTML,{waitUntil:'domcontentloaded'});await pg.waitForTimeout(1500);
const out=await pg.evaluate(([N,K0,CFGO,PSET])=>{let x=4243;Math.random=()=>{x=(x*16807)%2147483647;return x/2147483647};
 UI.mode='club';UI.nm='t';startGame(LIGA[0]);goUnemployed('t',0);save=()=>{};
 const cm0=E4.createMatch;E4.createMatch=(H,A,o)=>{o=o||{};if(CFGO)o.cfg=Object.assign({},o.cfg||{},CFGO);return cm0(H,A,o)};
 const all=CLUBS.filter(c=>c&&['ES','EN','DE','IT','FR'].includes(c.lg));const n=all.length;const P={};let tp=[0,0];const DB={};
 for(let k=K0;k<K0+N;k++){const h=all[(k*11+3)%n],a=all[(k*17+8)%n];if(h===a)continue;x=(4243+k*7919)%2147483647||1;
  const H=teamFor(h.i),A=teamFor(a.i);const PS=PSET;const sv=[];if(PS)for(const p of H.xi.concat(H.bench,A.xi,A.bench)){sv.push([p,p.shoot,p.str]);if(p.g!=="GK"){p.shoot=PS;p.str=PS}}const m=runMatch(H,A,{});const st=m.st;while(!m.done)m.step();for(const [p,v,w] of sv){p.shoot=v;p.str=w}
  for(const id in st.pr){const q=st.pr[id];if(!q.pa)continue;const p=pl(+id);const o=P[id]||(P[id]={g:p.g,pass:p.pass,n:p.name,pa:0,pc:0,tb:0,m:0});o.pa+=q.pa;o.pc+=q.pc;o.tb+=q.tb||0;o.m++}
  for(const k in (st.dbg||{}))if(k.startsWith('pq_')||k.startsWith('pk_'))DB[k]=(DB[k]||0)+st.dbg[k];tp[0]+=st.pass[0][0]+st.pass[1][0];tp[1]+=st.pass[0][1]+st.pass[1][1]}
 return {P,tp,DB}},[N,K0,CFGO,PSET]);require('fs').writeFileSync(OUT,JSON.stringify(out));await b.close()})();
