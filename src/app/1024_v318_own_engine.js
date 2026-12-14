/* v318 사용자 결정(2026-12-15): 경기 엔진은 감독 중인 리그만. 다른 리그(2부·해외)·컵·유럽대항전의 다른 경기는 빠른 계산 + 세부 기록 생성(gsGen, 0200).
   이전(v241·v274): 모든 리그를 백그라운드 엔진으로 → 계산 속도(노트북 초당 약 3경기)가 진행 속도를 못 따라가 대기열이 쌓이고(1.5시즌 8,682경기) 느려짐, 세부 기록도 일부 경기에만 남음.
   우리 리그 같은 날 다른 경기 미리 계산(v260)은 유지 */
const EA_OWN=true;
{const _il=eaIsLg;eaIsLg=function(f){return EA_OWN?false:_il(f)}}
{const _kl=eaKoList;eaKoList=function(){return EA_OWN?[]:_kl.apply(this,arguments)}}
{const _es=eaStart;eaStart=function(f){if(EA_OWN&&!(S.fixtures&&S.fixtures.indexOf(f)>=0))return null;return _es.apply(this,arguments)}}
{const _ep=engAllPre;engAllPre=function(){return EA_OWN?null:_ep.apply(this,arguments)}}
{const _eo=engAllOn;engAllOn=function(){if(!EA_OWN)return _eo();return !!S&&typeof SIMW!=='undefined'&&(SIMW.init?SIMW.ok:(simPoolInit(),SIMW.ok))&&!(typeof EA_OFF!=='undefined'&&EA_OFF)}}
/* v318 안전장치: 날짜가 지났는데 결과 없는 다른 리그 경기(늦게 반영 대기·옛 저장)가 남으면 divOtherDone이 계속 false → 시즌 종료·7월 1일 넘김이 막혀
   해가 바뀌도록 시즌이 안 넘어감(v317 진행 시험: 2026-27 시즌이 2029년 6월까지 안 끝남). 시즌 끝 판정 전에 지난 경기를 빠른 계산으로 마무리 */
{const _od=divOtherDone;divOtherDone=function(){try{const L=[];if(S.fixO)S.fixO.forEach(f=>{if(!f.res&&f.d<S.date)L.push(f)});if(S.fxE)for(const lg in S.fxE)S.fxE[lg].forEach(f=>{if(!f.res&&f.d<S.date)L.push(f)});L.forEach(f=>{f.__fast=1;fastMatch(f)})}catch(e){console.error(e)}return _od()}}
