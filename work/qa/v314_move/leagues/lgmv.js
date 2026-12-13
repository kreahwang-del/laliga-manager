const {chromium}=require('playwright');const fs=require('fs');
const LGS=process.env.LGS.split(','),N=+(process.env.N||60),OV=JSON.parse(process.env.OV||'{}');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.route(/tmssl|transfermarkt|google|gstatic|githubusercontent/,r=>r.abort());await pg.goto('file://'+process.env.HTML,{waitUntil:'domcontentloaded'});await pg.waitForTimeout(1200);
await pg.evaluate(OV=>{UI.mode='club';UI.nm='t';startGame(LIGA[0]);goUnemployed('t',0);save=()=>{};const _c=E4.createMatch;E4.createMatch=(H,A,o)=>_c(H,A,Object.assign({},o,{cfg:Object.assign({},(o&&o.cfg)||{},OV)}))},OV);
const out=[];
for(const lg of LGS){const r=await pg.evaluate(([lg,N])=>{const C=CLUBS.filter(c=>c&&c.lg===lg&&c.i!==S.club);if(C.length<4)return null;let x=17;Math.random=()=>{x=(x*16807)%2147483647;return x/2147483647};
  const R={lg,n:0,g:0,d:0,h:0,sh:0,sot:0,xg:0,G:[]};
  for(let k=0;k<N;k++){const h=C[(k*7)%C.length],a=C[(k*11+3)%C.length];if(h===a)continue;x=(k*7919+31)%2147483646+1;const m=runMatch(teamFor(h.i),teamFor(a.i),{});while(!m.done)m.step();const st=m.st;
   R.n++;const g=st.sc[0]+st.sc[1];R.g+=g;R.G.push(g);R.d+=st.sc[0]===st.sc[1]?1:0;R.h+=st.sc[0]>st.sc[1]?1:0;R.sh+=st.sh[0]+st.sh[1];R.sot+=(st.sot?st.sot[0]+st.sot[1]:0);R.xg+=st.xg[0]+st.xg[1]}
  return R},[lg,N]);if(r){out.push(r);fs.writeFileSync(process.env.OUT,JSON.stringify(out))}}
console.log('done',errs.slice(0,2));process.exit(0)})();
