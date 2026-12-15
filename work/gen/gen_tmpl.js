/* v318 다른 리그 세부 기록 생성(사용자 결정 2026-12-15: 엔진은 감독 리그만, 나머지는 빠른 계산 + 세부 기록 생성)
   모델: 엔진 AI 경기 4,000건(모든 리그)의 선수별 경기 기록으로 포지션별 적합(work/gen/fit.py)
   - 횟수 기록: 포아송 + 감마 과산포(엔진과 같은 경기별 흔들림), 특징 = 전력 차·팀 수준·팀 득실·본인 골·도움·능력치·드리블 유형
   - 성공 기록(유효 슈팅·패스 성공·공중볼·태클·드리블·크로스 성공): 시도 수에 대한 이항, 성공률은 로지스틱
   - 평점: 기록·결과로 선형 + 엔진 잔차 편차. GK 선방 = 상대 유효 슈팅 − 실점
   - 같은 경기 같은 결과(경기 키로 시드)
   v319: 교체 선수 포함(T._on, 출전 시간 비례: 횟수 기대값·xA 발생 확률에 분/90) */
const GSM=@@GSM@@;
function gsRng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296}}
function gsN(u){return Math.sqrt(-2*Math.log(u()+1e-12))*Math.cos(2*Math.PI*u())}
function gsGam(k,u){if(k<1)return gsGam(k+1,u)*Math.pow(u()+1e-12,1/k);const d=k-1/3,c=1/Math.sqrt(9*d);for(let i=0;i<50;i++){let x,v;do{x=gsN(u);v=1+c*x}while(v<=0);v=v*v*v;const U=u();if(U<1-.0331*x*x*x*x||Math.log(U)<.5*x*x+d*(1-v+Math.log(v)))return d*v}return k}
function gsPois(l,u){if(l<=0)return 0;if(l<30){const L=Math.exp(-l);let k=0,p=1;do{k++;p*=u()}while(p>L);return k-1}return Math.max(0,Math.round(l+Math.sqrt(l)*gsN(u)))}
function gsBin(n,p,u){if(n<=0)return 0;if(n<25){let k=0;for(let i=0;i<n;i++)if(u()<p)k++;return k}return Math.max(0,Math.min(n,Math.round(n*p+Math.sqrt(n*p*(1-p))*gsN(u))))}
function gsDot(w,x){let z=0;for(let i=0;i<w.length;i++)z+=w[i]*x[i];return z}
function gsFeat(p,d,team,gf,ga,g,a){const t=p.ds&&p.ds[0];const hb=[],dh=[];for(let i=0;i<GSM.nh;i++)hb.push(p.hab&&p.hab[i]>0?Math.log(p.hab[i]):0);for(let i=0;i<2;i++)dh.push(p.dh&&p.dh[i]>0?Math.log(p.dh[i]):0);return [1,d/5,(team-75)/5,gf,ga,g,a,...G.attrs.map(k=>((p[k]??10)-12)/4),((p.str??10)-12)/4,((p.comp??10)-12)/4,t==='S'||t==='K'?1:0,t==='C'||t==='T'||t==='P'?1:0,...hb,...dh,p.hab?1:0]}
/* 두 팀 선발 전원의 경기 기록 생성 → {id:{기록…, r}} */
function gsGen(H,A,x,y,ev,key){const u=gsRng(Math.floor(hsh('gs'+key)*4294967296));const av=t=>t.xi.reduce((s,p)=>s+effO(p),0)/Math.max(1,t.xi.length);const aH=av(H),aA=av(A);const out={},gk=[null,null],so=[0,0];
  [[H,0,x,y,aH-aA,aH],[A,1,y,x,aA-aH,aA]].forEach(([T,s,gf,ga,d,team])=>{(T._on||T.xi.map(p=>({p,a:0,b:90}))).forEach(on=>{const p=on.p,fm=(on.b-on.a)/90;const M=GSM.pos[p.g]||GSM.pos.CM;const g=ev.filter(e=>e.pid===p.id&&e.s===s).length,a=ev.filter(e=>e.aid===p.id&&e.s===s).length;const X=gsFeat(p,d,team,gf,ga,g,a);const o={g,a};
    for(const k in M.cnt){const [w,kk]=M.cnt[k];const l=fm*Math.exp(Math.min(8,gsDot(w,X)))*gsGam(kk,u)/kk;o[k]=gsPois(l,u)}
        for(const k in M.rat){const [b,w]=M.rat[k];o[k]=gsBin(o[b]||0,1/(1+Math.exp(-gsDot(w,X))),u)}
    if((o.sh||0)<g)o.sh=g;if(M.so)o.so=g+gsBin((o.sh||0)-g,1/(1+Math.exp(-gsDot(M.so,X))),u);if(M.xg){const [w,kk]=M.xg;const n=o.sh||0;o.xg=n?Math.round(n*Math.exp(Math.min(3,gsDot(w,X)))*gsGam(kk*n,u)/(kk*n)*1000)/1000:0}if(M.xa){const [w0,w1,kk]=M.xa;o.xa=u()<fm/(1+Math.exp(-gsDot(w0,X)))?Math.round(Math.exp(Math.min(3,gsDot(w1,X)))*gsGam(kk,u)/kk*1000)/1000:0}so[s]+=o.so||0;if(p.g==='GK'&&on.st!==0)gk[s]=p.id;out[p.id]=o;o._s=s;o._gf=gf;o._ga=ga})});
  for(let s=0;s<2;s++)if(gk[s]!=null)out[gk[s]].sv=Math.max(0,so[1-s]-(s?x:y));
  for(const id in out){const o=out[id],p=pl(+id);const M=GSM.pos[p.g]||GSM.pos.CM;if(!M.r)continue;const [RK,b,sd]=M.r;let r=b[0];RK.forEach((k,i)=>r+=b[i+1]*(o[k]||0));const n=RK.length;r+=b[n+1]*(o._gf>o._ga?1:0)+b[n+2]*(o._gf===o._ga?1:0)+b[n+3]*o._gf+b[n+4]*o._ga+gsN(u)*sd;o.r=Math.round(Math.max(5,Math.min(9.8,r))*10)/10}
  return out}
const GS_SS=['xg','xa','so','kp','bc','crc','pa','pc','da','dw','ta','tkw','it','at','aw','fc','tc','cr','rn','tb','ca','sv'];
function gsApply(o,q){const ss=q.ss=q.ss||{};GS_SS.forEach(k=>{if(o[k])ss[k]=+((ss[k]||0)+o[k]).toFixed(3)});q.shs=(q.shs||0)+(o.sh||0)}
