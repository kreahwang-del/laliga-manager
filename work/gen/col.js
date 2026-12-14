// 다른 리그 세부 기록 생성 모델용: AI끼리 엔진 경기 → 선수별 경기 기록 + 특징 수집
// 사용: HTML=.. N=.. K0=.. OUT=.. node col.js
const {chromium}=require('playwright');const HTML=process.env.HTML,N=+(process.env.N||100),K0=+(process.env.K0||0),OUT=process.env.OUT;
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.route(/tmssl|transfermarkt|googleapis|gstatic|githubusercontent|google/,r=>r.abort());await pg.goto('file://'+HTML,{waitUntil:'domcontentloaded'});await pg.waitForTimeout(1500);
const out=await pg.evaluate(([N,K0])=>{let x=9173;Math.random=()=>{x=(x*16807)%2147483647;return x/2147483647};
 UI.mode='club';UI.nm='t';startGame(LIGA[0]);goUnemployed('t',0);save=()=>{};
 const LG={};CLUBS.forEach(c=>{if(c&&c.lg)(LG[c.lg]=LG[c.lg]||[]).push(c)});const lgs=Object.keys(LG).filter(k=>LG[k].length>=10).sort();
 const AT=G.attrs;const rows=[];const KS=['g','a','r','sh','so','kp','tc','pa','pc','at','aw','ta','tkw','da','dw','it','fc','fd','sv','cr','crc','xg','xa','rn','tb','ca','bc'];
 for(let k=K0;k<K0+N;k++){const lg=lgs[k%lgs.length],cs=LG[lg],n=cs.length;const h=cs[(k*7+1)%n],a=cs[(k*13+5)%n];if(h===a)continue;x=(9173+k*7919)%2147483647||1;
  const H=teamFor(h.i),A=teamFor(a.i);const av=t=>t.xi.reduce((s,p)=>s+effO(p),0)/Math.max(1,t.xi.length);const avH=av(H),avA=av(A);
  const m=runMatch(H,A,{});while(!m.done)m.step();const st=m.st;m.finalize();
  const sc=st.sc;[H,A].forEach((T,s)=>{const subs=(st.subs&&st.subs[s])||[];const pls=T.xi.concat(subs.map(z=>z.inP||z.in).filter(Boolean));
   pls.forEach(p=>{const q=st.pr[p.id];if(!q)return;const si=subs.find(z=>(z.inP||z.in)===p||((z.inP||z.in)&&(z.inP||z.in).id===p.id)),so=subs.find(z=>(z.out)&&z.out.id===p.id);const mn=si?Math.max(1,90-si.m):so?so.m:90;
    rows.push([lg,p.id,p.g,s,mn,si?0:1,+(s?avA-avH:avH-avA).toFixed(2),+(s?avA:avH).toFixed(1),sc[s],sc[1-s],p.ovr,(p.ds?p.ds[0]+p.ds[1]:''),...AT.map(k=>p[k]??10),p.str??10,p.comp??10,(p.hab||[]).map(v=>+Math.log(v).toFixed(3)),(p.dh||[]).map(v=>+Math.log(v).toFixed(3)),KS.map(k=>Math.round((+q[k]||0)*1000)/1000)])})})}
 return {AT,KS,rows}},[N,K0]);out.errs=errs.slice(0,5);require('fs').writeFileSync(OUT,JSON.stringify(out));await b.close()})();
