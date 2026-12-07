/* v313 성능: 이적시장 기간 '계속' 대기(사용자 세이브 2030-08 측정) — 결과는 바꾸지 않음
   ① scrAm(구단별 이적료 상각액)이 호출마다 S.am 전체(시즌이 갈수록 누적, 2030년 2,407건)를 훑던 것 → 구단별 합산을 한 번 만들어 재사용.
      같은 순서로 더하므로 값이 바이트 단위로 같음. S.am이 바뀌는 곳(completeTransfer)·시즌·세이브가 바뀌면 다시 만듦.
   ② AI 이적(aiBuyDay)·선수단 정리(scrTrimDay)·임대(aiLoanWeek) 처리 중에는 squadOf 결과를 구단별로 기억(배열은 매번 복사).
      선수 정보가 바뀌는 setP·completeTransfer·선수단 캐시 재생성 때마다 비움. 처리 밖에서는 기존과 같이 매번 새로 만듦. */
{let AMO=null,AMY=null,AMS=null;
 scrAm=function(c){const A=S.am||{};if(AMO!==A||AMY!==S.season||!AMS){AMO=A;AMY=S.season;AMS={};const y=S.season;for(const id in A){const x=A[id];if(y<=x.u)AMS[x.c]=(AMS[x.c]||0)+x.a}}return AMS[c]||0};
 const _ct=completeTransfer;completeTransfer=function(){AMS=null;if(SQM)SQM.m={};try{return _ct.apply(this,arguments)}finally{AMS=null;if(SQM)SQM.m={}}};
}
let SQM=null;
{const _sq=squadOf;squadOf=function(c){if(!SQM)return _sq(c);if(SQM.q!==SQC||!SQC){SQM.m={};SQM.q=SQC}const m=SQM.m[c];if(m)return m.slice();const r=_sq(c);SQM.q=SQC;SQM.m[c]=r;return r.slice()};
 const _sp=setP;setP=function(){if(SQM)SQM.m={};try{return _sp.apply(this,arguments)}finally{if(SQM)SQM.m={}}};
 for(const n of ['aiBuyDay','scrTrimDay','aiLoanWeek']){const f=window[n];if(typeof f!=='function')continue;window[n]=function(){const top=!SQM;if(top)SQM={m:{},q:SQC};try{return f.apply(this,arguments)}finally{if(top)SQM=null}}}
}
