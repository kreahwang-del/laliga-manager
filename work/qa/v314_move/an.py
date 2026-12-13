# v314 이동 현실화 QA 분석
#  python3 an.py <접두어>                 → 이동 지표 + 결과 지표 요약(한 세트)
#  python3 an.py <기준 접두어> <후보 접두어> → 후보-기준 차이, 95% 구간, 합격 판정(criteria.md 기준)
#  python3 an.py --hash <접두어A> <접두어B> → 같은 k 경기의 사건 해시(hE)·위치 해시(hP) 일치 여부(스위치 끔 동일성 검사)
# 접두어: par.sh에 준 출력 접두어(<접두어>_*.json을 모두 읽음)
import json, glob, math, sys, collections

def ld(p):
    R = []
    for f in sorted(glob.glob(p + '_*.json')): R += json.load(open(f))
    R.sort(key=lambda o: o['k']); return R

def ms(x):
    n = len(x)
    if n == 0: return float('nan'), float('nan')
    m = sum(x) / n; s = math.sqrt(sum((a - m) ** 2 for a in x) / max(1, n - 1)); return m, s / math.sqrt(n)

POS = ['CB', 'FB', 'DM', 'CM', 'AM', 'W', 'ST', 'GK']

# ---------------- 이동 지표 ----------------
def move(R):
    """풀타임(85분+) 선수만. 포지션별 평균. 반환: {pos: {지표: 값}} + 'OUT'(필드 전체)"""
    by = collections.defaultdict(list)
    for o in R:
        for p in o['mv']:
            if p['min'] < 85 or p['g'] not in POS: continue
            by[p['g']].append(p)
            if p['g'] != 'GK': by['OUT'].append(p)
    res = {}
    for g, L in by.items():
        n = len(L); T = [sum(p['bt']) for p in L]; D = [max(1, p['d']) for p in L]
        r = {'n': n,
             'km': sum(p['d'] for p in L) / n / 1000,
             'hsr': sum(p['bd'][3] + p['bd'][4] for p in L) / n,   # ≥5.5 m/s (≥19.8 km/h) 거리 m
             'spr': sum(p['bd'][4] for p in L) / n,                # ≥7 m/s (≥25.2 km/h) 거리 m
             'n_spr1': sum(p['spr1'] for p in L) / n,              # ≥7 m/s 구간 진입 횟수(0.5초 1샘플 이상)
             'n_spr2': sum(p['spr2'] for p in L) / n,              # ≥7 m/s 1초(2샘플) 이상 지속 횟수
             'vmax': sorted(p['vmax'] for p in L)[n // 2],         # 경기 최고 속도(0.5초 평균) 중앙값
             'tPct': [sum(p['bt'][i] for p in L) / sum(T) * 100 for i in range(5)],
             'dPct': [sum(p['bd'][i] for p in L) / sum(D) * 100 for i in range(5)],
             'rsDpct': sum(p['rsD'] for p in L) / sum(D) * 100,   # 재시작 대기 중 이동 거리 비중
             'rsV': sum(p['rsD'] for p in L) / max(1, sum(p['rsT'] for p in L)),
             'ipD': sum(p['ipD'] for p in L) / n, 'opD': sum(p['opD'] for p in L) / n}
        # 마지막 15분(75분~종료, 추가시간 포함) 분당 거리 / 첫 15분 분당 거리
        dec = [(p['blk'][5] / max(1, p['min'] - 75)) / (p['blk'][0] / 15) for p in L if p['blk'][0] > 0 and p['min'] > 88]
        r['late'] = (sum(dec) / len(dec) - 1) * 100 if dec else float('nan')
        r['acc6'] = sum(p.get('acc6', 0) for p in L) / n                       # 0.5초 사이 +3 m/s 이상 가속(≥6 m/s²) 횟수
        r['rsHpct'] = sum(p.get('rsH', 0) for p in L) / max(1, sum(p['rsD'] for p in L)) * 100  # 재시작 중 이동 가운데 ≥5.5 m/s 비중
        pa = sorted(((p['pa'], i, p) for i, p in enumerate(L) if p.get('pa') is not None), key=lambda t: (t[0], t[1])) if g != 'GK' else []
        if len(pa) >= 30:  # 속도(pace) 상위 1/3 vs 하위 1/3: 최고 속도·질주 거리 차
            lo = [p for _, _, p in pa[:len(pa) // 3]]; hi = [p for _, _, p in pa[-(len(pa) // 3):]]
            md = lambda X, f: sorted(f(p) for p in X)[len(X) // 2]
            r['paV'] = (md(lo, lambda p: p['vmax']), md(hi, lambda p: p['vmax']))
            r['paS'] = (sum(p['bd'][4] for p in lo) / len(lo), sum(p['bd'][4] for p in hi) / len(hi))
        res[g] = r
    return res

def pmove(M, title=''):
    print(f'== 이동 지표(풀타임 85분+ 선수) {title}')
    print('pos    n    km   HSR≥5.5m  SPR≥7m  질주회(≥.5s/≥1s)  vmax   후반말 분당거리%  재시작거리%')
    for g in ['OUT'] + POS:
        if g not in M: continue
        r = M[g]
        print(f"{g:4s} {r['n']:5d} {r['km']:5.2f} {r['hsr']:8.0f} {r['spr']:7.0f}   {r['n_spr1']:5.1f}/{r['n_spr2']:5.1f}    {r['vmax']:5.2f}  {r['late']:+6.1f}        {r['rsDpct']:5.1f}")
    o = M['OUT']
    print(f"필드: 급가속(0.5초에 +3m/s↑) {o['acc6']:.0f}회/경기, 재시작 중 이동의 ≥5.5m/s 거리 비중 {o['rsHpct']:.1f}%, 재시작 평균속도 {o['rsV']:.2f} m/s")
    if 'paV' in o: print(f"필드: 스피드 하위1/3 vs 상위1/3 — 최고속도 중앙값 {o['paV'][0]:.2f} vs {o['paV'][1]:.2f} m/s, 질주거리 {o['paS'][0]:.0f} vs {o['paS'][1]:.0f} m")
    print('필드 속도구간(<2 / 2-4 / 4-5.5 / 5.5-7 / 7+ m/s) 시간%:', ' / '.join(f'{v:.1f}' for v in o['tPct']))
    print('                                          거리%:', ' / '.join(f'{v:.1f}' for v in o['dPct']))

# 이동 목표 범위(criteria.md 2-1과 동일). (지표, 포지션, 하한, 상한, 필수 여부)
# 2026-12-13 사용자 결정: CM·AM·W·ST 총거리, W·ST 고속(HSR)은 필수→권고로 하향
MVT = [('km', 'OUT', 10.0, 12.0, 1), ('km', 'CB', 9.4, 11.0, 1), ('km', 'FB', 10.0, 11.8, 1), ('km', 'DM', 10.6, 12.5, 1),
       ('km', 'CM', 10.8, 12.5, 0), ('km', 'AM', 10.6, 12.5, 0), ('km', 'W', 10.2, 12.0, 0), ('km', 'ST', 9.8, 11.8, 0), ('km', 'GK', 4.5, 6.5, 1),
       ('hsr', 'OUT', 600, 1200, 1), ('hsr', 'CB', 400, 900, 1), ('hsr', 'FB', 750, 1350, 1), ('hsr', 'CM', 700, 1250, 1),
       ('hsr', 'W', 800, 1450, 0), ('hsr', 'ST', 700, 1350, 0), ('hsr', 'GK', 0, 150, 1),
       ('spr', 'OUT', 120, 380, 1), ('spr', 'CB', 60, 260, 1), ('spr', 'FB', 150, 480, 1), ('spr', 'W', 180, 520, 1), ('spr', 'ST', 150, 480, 1), ('spr', 'GK', 0, 50, 1),
       ('dPct0_4', 'OUT', 65, 82, 1), ('dPct4_55', 'OUT', 12, 24, 1), ('dPct55', 'OUT', 5, 12, 1),
       ('tPct55', 'OUT', 0, 5, 1), ('tPct2', 'OUT', 50, 80, 0),
       ('n_spr2', 'OUT', 15, 70, 0), ('vmax', 'OUT', 8.3, 9.9, 0), ('late', 'OUT', -25, -3, 0),
       ('rsV', 'OUT', 0, 1.6, 0), ('rsHpct', 'OUT', 0, 10, 0)]

def mvcheck(M):
    print('== 이동 목표 범위 판정 (필수=1, 권고=0)')
    o = M['OUT']; o['dPct0_4'] = o['dPct'][0] + o['dPct'][1] + 0; o['dPct4_55'] = o['dPct'][2]; o['dPct55'] = o['dPct'][3] + o['dPct'][4]
    o['tPct55'] = o['tPct'][3] + o['tPct'][4]; o['tPct2'] = o['tPct'][0]
    bad = 0
    for k, g, lo, hi, req in MVT:
        if g not in M or k not in M[g]: continue
        v = M[g][k]; ok = lo <= v <= hi
        if not ok and req: bad += 1
        print(f"  {k:9s} {g:4s} {v:8.2f}  목표 {lo}~{hi}  {'필수' if req else '권고'}  {'OK' if ok else '벗어남'}")
    # 포지션 순서: CB 총거리·고속거리가 필드 최저권, 중앙 MF 총거리 최고권
    fp = [g for g in ('CB', 'FB', 'DM', 'CM', 'AM', 'W', 'ST') if g in M]
    ordk = min(fp, key=lambda g: M[g]['km']) == 'CB' and min(fp, key=lambda g: M[g]['hsr']) == 'CB' and max(fp, key=lambda g: M[g]['km']) in ('CM', 'DM', 'AM')
    print(f"  포지션 순서(CB 총거리·고속 최저, CM/DM/AM 총거리 최고): {'OK' if ordk else '벗어남'} (필수)")
    if not ordk: bad += 1
    if 'paV' in o:
        pk = o['paV'][1] > o['paV'][0] and o['paS'][1] > o['paS'][0]
        print(f"  스피드 능력치 반영(상위1/3 최고속도·질주거리 > 하위1/3): {'OK' if pk else '벗어남'} (필수)")
        if not pk: bad += 1
    print(f'  → 필수 벗어남 {bad}건')

# ---------------- 결과 지표(경기 단위 값 목록) ----------------
def series(R):
    """지표별 [(k, 값)] 목록. 경기 단위 지표는 경기당 1개(같은 k끼리 짝 비교 가능), 득점 단위 지표(GOALLV)는 득점마다 1개"""
    S = collections.defaultdict(list)
    for o in R:
        k = o['k']; sc = o['sc']; g = sc[0] + sc[1]
        def put(name, v): S[name].append((k, v))
        put('골/경기', g)
        put('무승부율', 1.0 if sc[0] == sc[1] else 0.0)
        put('홈승률', 1.0 if sc[0] > sc[1] else 0.0)
        if abs(o['hr'] - o['ar']) >= 15:
            put('강팀승률(평판차15+)', 1.0 if (sc[0] > sc[1] if o['hr'] > o['ar'] else sc[1] > sc[0]) else 0.0)
            hi = 0 if o['hr'] > o['ar'] else 1
            put('강팀 점유율', o['pos'][hi] / max(1, sum(o['pos'])))
        put('슈팅/팀', sum(o['sh']) / 2); put('유효슈팅/팀', sum(o['sot']) / 2)
        put('xG/팀', sum(o['xg']) / 2)
        put('골/xG(경기)', g / max(.01, sum(o['xg'])))
        put('파울/팀', sum(o['fo']) / 2); put('경고/팀', sum(o['yc']) / 2); put('퇴장/경기', sum(o['rc']))
        put('코너/팀', sum(o['cor']) / 2); put('오프사이드/팀', sum(o['off']) / 2)
        pa = [o['pass'][s][0] + o['pass'][s][1] for s in (0, 1)]
        put('패스시도/팀', sum(pa) / 2); put('패스성공률', (o['pass'][0][0] + o['pass'][1][0]) / max(1, sum(pa)))
        put('태클시도/팀', (o['prs'][0]['tk'] + o['prs'][1]['tk']) / 2); put('가로채기/팀', (o['prs'][0]['it'] + o['prs'][1]['it']) / 2)
        put('볼탈환/팀', sum(o['reg']) / 2); put('공격3분의1 탈환/팀', sum(o['regH']) / 2)
        # PPDA 근사: 상대 패스 시도 ÷ (우리 태클 시도+가로채기+파울), 경기장 전체 기준(실제 PPDA는 상대 진영 60%만) — 두 팀 평균
        put('PPDA근사', sum(pa[1 - s] / max(1, o['prs'][s]['tk'] + o['prs'][s]['it'] + o['fo'][s]) for s in (0, 1)) / 2)
        put('교체/팀', (len(o['subs'][0]) + len(o['subs'][1])) / 2)
        f1 = [min(L) for L in o['subs'] if L]
        if f1: put('첫 교체 분', sum(f1) / len(f1))
        put('종료 피로(평균)', sum(o['fat']) / 2)
        if 'cr' in o:  # v314 6차부터 기록(크로스·슈팅 기록): st.cross(세트피스 공중볼 포함), 슈팅 로그(opt.shotLog)
            put('크로스/팀', sum(o['cr']) / 2); put('크로스-코너(근사)/팀', (sum(o['cr']) - sum(o['cor'])) / 2)
            S2 = o['shl']; n2 = max(1, len(S2))
            put('크로스 슈팅/팀', sum(1 for e in S2 if e[0] in ('header', 'lowcross')) / 2)
            put('헤더 슈팅/팀', sum(1 for e in S2 if e[0] == 'header') / 2)
            put('크로스 골/경기', sum(1 for x in o['gs'] if x['ty'] in ('cross', 'lowcross', 'corner')))
            for e in S2:
                put('박스 안 슈팅 비중', float(e[1])); put('중거리 슈팅 비중', float(e[2]))
        for x in o['gs']:
            put('헤더 골 비중', 1.0 if x['ty'] in ('cross', 'corner') else 0.0)
            put('오픈크로스 골 비중', 1.0 if x['ty'] in ('cross', 'lowcross') else 0.0)
            put('중거리 득점 비중', 1.0 if x['ty'] == 'longshot' else 0.0)
            put('76분+ 득점 비중', 1.0 if (x['m'] or 0) > 75 else 0.0)
    return S

GOALLV = {'중거리 득점 비중', '76분+ 득점 비중', '헤더 골 비중', '오픈크로스 골 비중', '박스 안 슈팅 비중', '중거리 슈팅 비중'}
vals = lambda L: [v for _, v in L]

# 허용 범위: ('rel', r) = 기준선 대비 ±r 비율, ('abs', a) = ±a(%p 등 절대값). criteria.md 2장과 동일하게 유지
TOL = {'골/경기': ('rel', .05), '무승부율': ('abs', .03), '홈승률': ('abs', .03), '강팀승률(평판차15+)': ('abs', .04),
       '슈팅/팀': ('rel', .06), '유효슈팅/팀': ('rel', .08),  # 유효슈팅 ±6%→±8%: 2026-12-13 사용자 결정(5차 +6.5% 보류 건 이후 사후 완화)
       'xG/팀': ('rel', .06), '골/xG(경기)': ('rel', .08),
       '파울/팀': ('rel', .08), '경고/팀': ('rel', .10), '퇴장/경기': ('abs', .05),
       '코너/팀': ('rel', .10), '오프사이드/팀': ('rel', .15), '패스시도/팀': ('rel', .06), '패스성공률': ('abs', .015),
       '강팀 점유율': ('abs', .02), '태클시도/팀': ('rel', .10), '가로채기/팀': ('rel', .10),
       '볼탈환/팀': ('rel', .08), '공격3분의1 탈환/팀': ('rel', .15), 'PPDA근사': ('rel', .10),
       '중거리 득점 비중': ('abs', .03), '76분+ 득점 비중': ('abs', .04),
       '교체/팀': ('abs', .3),
       # 크로스 관련(6차 추가, 관찰). 2026-12-13 사용자 결정으로 잠정 허용 범위를 정식 기준으로 채택(기준선≈실제 리그 수준 근거)
       '크로스/팀': ('rel', .10), '크로스-코너(근사)/팀': ('rel', .10), '크로스 슈팅/팀': ('rel', .10), '헤더 슈팅/팀': ('rel', .10), '크로스 골/경기': ('rel', .15),
       '헤더 골 비중': ('abs', .03), '오픈크로스 골 비중': ('abs', .03), '박스 안 슈팅 비중': ('abs', .03), '중거리 슈팅 비중': ('abs', .03), '첫 교체 분': ('abs', 3), '종료 피로(평균)': ('rel', .10)}

def fmt(x):
    return f'{x:.3f}' if abs(x) < 10 else f'{x:.1f}'

def pout(S, title=''):
    print(f'== 결과 지표 {title}')
    for k, v in S.items():
        m, se = ms(vals(v)); print(f'  {k:18s} {fmt(m):>8s} ±{fmt(1.96*se)}  (n={len(v)})')

def cmp(SA, SB):
    print('== 결과 회귀: 후보 − 기준 (95% 구간), 허용 범위, 판정')
    print('   경기 단위 지표는 같은 k(같은 대진) 짝 비교, 득점 단위 지표는 독립 비교')
    print('   판정: 통과=추정치가 허용 안 / 불합격=95%구간 전체가 허용 밖 / 보류=추정치는 밖이나 구간이 걸침(표본 늘릴 것)')
    bad = hold = 0; nm = len(SA['골/경기']); ncom = len(set(dict(SA['골/경기'])) & set(dict(SB['골/경기'])))
    for k in SA:
        if k not in SB: continue
        t = TOL.get(k)
        if not t: continue
        A, B = SA[k], SB[k]; ma = ms(vals(A))[0]; mb = ms(vals(B))[0]
        da = dict(A) if k not in GOALLV else {}; db = dict(B) if k not in GOALLV else {}
        com = [q for q in da if q in db]
        if k not in GOALLV and len(com) >= .8 * min(len(A), len(B)):
            D = [db[q] - da[q] for q in com]; d, se = ms(D); sdu = math.sqrt(len(D)) * se; per = len(com) / max(1, ncom); how = '짝'
        else:
            sa, sb = ms(vals(A))[1], ms(vals(B))[1]; d = mb - ma; se = math.sqrt(sa * sa + sb * sb); sdu = sa * math.sqrt(2 * len(A)); per = len(A) / max(1, nm); how = '독립'
        tol = t[1] * abs(ma) if t[0] == 'rel' else t[1]
        if abs(d) <= tol: v = '통과'
        elif abs(d) - 1.96 * se > tol: v = '불합격'; bad += 1
        else: v = '보류'; hold += 1
        # 차이의 95% 구간 반폭이 허용폭 이하가 되는 경기 수(세트당): (1.96·sd_diff/tol)^2 ÷ 경기당 표본 수
        nreq = math.ceil((1.96 * sdu / tol) ** 2 / max(1e-9, per)) if tol > 0 else 0
        print(f'  {k:18s} 기준 {fmt(ma):>7s} 후보 {fmt(mb):>7s} 차 {d:+.3f} [{d-1.96*se:+.3f},{d+1.96*se:+.3f}] 허용 ±{fmt(tol)} {how} {v}  (필요 경기≈{nreq})')
    print(f'  → 불합격 {bad}건, 보류 {hold}건')

def hashcmp(A, B):
    ka = {o['k']: o for o in A}; same = diff = 0; ex = []
    for o in B:
        a = ka.get(o['k'])
        if not a: continue
        if a['hE'] == o['hE'] and a['hP'] == o['hP']: same += 1
        else: diff += 1; ex.append(o['k'])
    print(f'해시 비교: 같은 경기 {same+diff}건 중 일치 {same}, 불일치 {diff}', ('예: k=' + ','.join(map(str, ex[:10]))) if ex else '')
    return diff == 0

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--hash':
        ok = hashcmp(ld(a[1]), ld(a[2])); sys.exit(0 if ok else 1)
    A = ld(a[0]); print(f'기준 {a[0]}: {len(A)}경기, 순간이동 제외 {sum(o["jumps"] for o in A)/max(1,len(A)):.0f}회/경기')
    MA = move(A); pmove(MA, '(기준)')
    SA = series(A)
    if len(a) > 1:
        B = ld(a[1]); print(f'\n후보 {a[1]}: {len(B)}경기'); MB = move(B); pmove(MB, '(후보)'); mvcheck(MB); SB = series(B); cmp(SA, SB)
    else:
        mvcheck(MA); pout(SA, '(기준)')
