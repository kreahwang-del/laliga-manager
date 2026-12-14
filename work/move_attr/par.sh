#!/bin/bash
# par.sh <HTML> <출력접두어> <총경기> [CFG] — 100경기씩 4병렬, LG 환경변수(기본 EN)
D=$(cd "$(dirname "$0")" && pwd); HTML=$1; PFX=$2; TOT=${3:-400}; CFGJ=${4:-}
export NODE_PATH=$(npm root -g)
seq 0 100 $((TOT-1)) | xargs -P ${J:-4} -I{} sh -c "HTML='$HTML' LG='${LG:-EN}' N=100 K0={} SEED=\${SEED:-4243} OUT='${PFX}_{}.json' CFG='$CFGJ' node '$D/runpl.js'"
