# 7주차 · 2비트 카운터를 게이트 식으로 만들고, 상태기계와 클록 조건을 계산한다
from itertools import product

ENABLE = [1, 1, 0, 1, 1]                 # 에지마다의 활성 신호
RESET = [0, 0, 0, 0, 0]                  # 에지마다의 동기 초기화 신호 (활성보다 우선)
DETECT = [1, 1, 1, 0, 1, 1]              # "최근 두 입력이 모두 1" 검출기의 입력
T_CQ, T_LOGIC_MAX, T_LOGIC_MIN, T_SETUP, T_HOLD = 100, 700, 20, 100, 50     # ps


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"    검사 통과: {actual!r}")


def count(states):                       # 산술로 쓴 규칙: 활성일 때 (q+1) mod 4
    value = 0
    trace = []
    for enable in states:
        value = (value + enable) % 4
        trace.append(value)
    return trace


def next_bits(q1, q0, e, reset=0):       # 게이트로 쓴 규칙: 조합 논리의 출력 d1, d0
    d0 = q0 ^ e
    d1 = q1 ^ (q0 & e)
    return d1 & (1 - reset), d0 & (1 - reset)


def clocked(enables, resets, trace=False):
    q1 = q0 = 0
    states = []
    for edge, (e, r) in enumerate(zip(enables, resets), 1):
        d1, d0 = next_bits(q1, q0, e, r)
        if trace:
            print(f"     {edge}     {e}      {r}       {q1}{q0}     {d1}{d0}      {2 * d1 + d0}")
        q1, q0 = d1, d0                  # 에지: 두 플립플롭이 동시에 d 를 저장한다
        states.append(2 * q1 + q0)
    return states


def detector(inputs, need=2):            # 상태 = 연속한 1 의 수, need 에서 멈춘다
    state, rows = 0, []
    for x in inputs:
        state = min(state + 1, need) if x else 0
        rows.append((state, int(state == need)))
    return rows


print("[1] 에지  활성  초기화  에지 전 q  d   에지 뒤 상태")
states = clocked(ENABLE, RESET, trace=True)
print(f"    상태 {states}")
check(count([1, 1, 0, 1, 1]), [1, 2, 2, 3, 0])
if not any(RESET):
    check(states, count(ENABLE))
check(all(clocked(e, [0] * 6) == count(e) for e in product((0, 1), repeat=6)), True)

print("[2] 입력  연속한 1  출력")
rows = detector(DETECT)
for x, (state, out) in zip(DETECT, rows):
    print(f"      {x}       {state}       {out}")
check([out for _, out in rows], [a & b for a, b in zip([0] + DETECT, DETECT)])

period = T_CQ + T_LOGIC_MAX + T_SETUP
half = T_CQ + T_LOGIC_MAX / 2 + T_SETUP
print(f"[3] 최소 주기 {T_CQ}+{T_LOGIC_MAX}+{T_SETUP} = {period} ps → 최대 {1e6 / period:.1f} MHz")
print(f"    논리를 반으로 나누면 {half:g} ps → {1e6 / half:.1f} MHz, {period / half:.2f}배")
margin = T_CQ + T_LOGIC_MIN - T_HOLD
print(f"    유지 시간 여유 {T_CQ}+{T_LOGIC_MIN}-{T_HOLD} = {margin} ps (주기가 들어가지 않는다)")
assert margin >= 0, "유지 시간 위반: 클록을 늦춰도 해결되지 않는다"
print("PASS 게이트 식의 카운터가 mod 4 규칙과 일치, 준비·유지 조건 만족")
