#!/bin/bash
# 병렬 실행(2코어): par.sh <HTML> <출력 접두어> <총 경기 수> [CFG JSON]
# 예) bash par.sh /tmp/qa_base.html /home/claude/laliga-manager/work/qa/v314_move/base 600
#     bash par.sh /tmp/qa_new.html  /tmp/v314off 600 '{"mvOn":0}'   ← 스위치 이름은 구현에 맞게
# 환경변수: START(첫 k, 기본 0) SEED(기본 4243) J(병렬 수, 기본 2)
# 결과: <접두어>_<K0>.json (150경기씩). 분석: python3 an.py <접두어> [<비교 접두어>]
D=$(cd "$(dirname "$0")" && pwd)
# CH(묶음 크기)=150 고정: 앞 경기 상태가 뒤 경기에 이어지므로 기준선과 같은 묶음이어야 비교 가능
HTML=$1; PFX=$2; TOT=${3:-600}; CFGJ=${4:-}; CH=150; J=${J:-2}
export NODE_PATH=$(npm root -g)
seq ${START:-0} $CH $((TOT-1)) | xargs -P $J -I{} sh -c "HTML='$HTML' N=$CH K0={} SEED=\${SEED:-4243} OUT='${PFX}_{}.json' CFG='$CFGJ' node '$D/run.js'"
