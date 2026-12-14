# 적합한 모델(json) → src/app/1025_v318_gen_stats.js
import json,sys
M=json.load(open(sys.argv[1]));T=open(sys.argv[2]).read()
open(sys.argv[3],'w').write(T.replace('@@GSM@@',json.dumps(M,separators=(',',':'))))
