# 3주차 · 물리 시계의 오프셋 추정, 램포트 시계, 벡터 시계와 동시 사건 판별
from itertools import combinations

N = 3
# 사건 목록: (이름, 프로세스, 종류, 메시지). 위에서 아래로 한 줄씩 일어난다
EVENTS = [
    ("a", 0, "local", None), ("b", 0, "send", "m1"),
    ("e", 1, "local", None), ("f", 1, "recv", "m1"), ("g", 1, "send", "m2"),
    ("i", 2, "local", None), ("j", 2, "recv", "m2"),
    ("c", 0, "local", None), ("k", 2, "send", "m3"), ("d", 0, "recv", "m3"),
]

lamport, vector = [0] * N, [[0] * N for _ in range(N)]
in_flight, L, V = {}, {}, {}
print("사건  프로세스  종류        램포트  벡터")
for name, p, kind, msg in EVENTS:
    if kind == "recv":                                   # 수신: 받은 값과 합친 뒤 증가
        sent_l, sent_v = in_flight.pop(msg)
        lamport[p] = max(lamport[p], sent_l)
        vector[p] = [max(x, y) for x, y in zip(vector[p], sent_v)]
    lamport[p] += 1                                      # 모든 사건에서 자기 칸을 1 올린다
    vector[p][p] += 1
    if kind == "send":
        in_flight[msg] = (lamport[p], list(vector[p]))   # 메시지에 시각을 실어 보낸다
    L[name], V[name] = lamport[p], tuple(vector[p])
    print(f" {name}     P{p}      {kind:<5} {msg or '':<4}   {L[name]:>3}    {list(V[name])}")

def before(x, y):                                        # 벡터 시계로 본 x → y (happened-before)
    return all(a <= b for a, b in zip(V[x], V[y])) and V[x] != V[y]

concurrent = [(x, y) for x, y in combinations(sorted(V), 2) if not before(x, y) and not before(y, x)]
ordered = [(x, y) for x in V for y in V if before(x, y)]
print(f"\n인과 순서가 있는 쌍 {len(ordered)}개, 동시(concurrent)인 쌍 {len(concurrent)}개")
print("동시인 쌍:", " ".join(x + "∥" + y for x, y in concurrent))
misleading = [(x, y) for x, y in concurrent if L[x] != L[y]]
x, y = min(misleading, key=lambda pair: (-abs(L[pair[0]] - L[pair[1]]), pair))
print(f"램포트 값은 다르지만 동시인 쌍 {len(misleading)}개. 예: L({x})={L[x]}, L({y})={L[y]}, V({x})={list(V[x])}, V({y})={list(V[y])}")

# 물리 시계: 요청 t1 → 서버 수신 t2 → 서버 송신 t3 → 응답 수신 t4 (t1, t4 는 내 시계, t2, t3 는 서버 시계)
t1, t2, t3, t4 = 1000, 1120, 1124, 1028
delay = (t4 - t1) - (t3 - t2)
offset = ((t2 - t1) + (t3 - t4)) / 2
print(f"\n왕복 지연 {delay} ms, 추정 오프셋 {offset:+.0f} ms (오차 한계 ±{delay / 2:.0f} ms)")

assert all(L[x] < L[y] for x, y in ordered)              # 시계 조건: x → y 이면 L(x) < L(y)
assert len(ordered) + len(concurrent) == len(EVENTS) * (len(EVENTS) - 1) // 2
assert V["d"] == (4, 3, 3) and L["d"] == 7 and ("c", "j") in concurrent
assert (delay, offset) == (24, 108.0)
print(f"PASS 사건 10개의 쌍 45개 가운데 {len(ordered)}쌍은 인과 순서가 있고 {len(concurrent)}쌍은 동시다")
