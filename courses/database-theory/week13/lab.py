# 13주차 · 스케줄의 충돌 직렬 가능성을 선행 그래프로 판정한다
import re

SCHEDULES = {                                             # r1(A) = T1 이 A 를 읽는다, w2(B) = T2 가 B 에 쓴다
    "S1 직렬":     "r1(A) w1(A) r1(B) w1(B) r2(A) w2(A) r2(B) w2(B)",
    "S2 교차":     "r1(A) w1(A) r2(A) w2(A) r1(B) w1(B) r2(B) w2(B)",
    "S3 갱신 손실": "r1(A) r2(A) w1(A) w2(A)",
    "S4 세 개":    "r2(A) r1(B) w2(A) r3(A) w1(B) w3(A) r2(B) w2(B)",
}
PROGRAMS = {1: lambda v: v + 50, 2: lambda v: v + 30}     # S3 에서 각 트랜잭션이 A 에 하는 일
INITIAL_A = 100


def parse(text):
    return [(int(t), op, item) for op, t, item in re.findall(r"([rw])(\d+)\((\w+)\)", text)]


def precedence_graph(ops):
    """다른 트랜잭션의 두 연산이 같은 항목을 건드리고 하나라도 쓰기면 충돌: 먼저 한 쪽 → 나중 쪽."""
    edges = set()
    for i, (t1, op1, x1) in enumerate(ops):
        for t2, op2, x2 in ops[i + 1:]:
            if t1 != t2 and x1 == x2 and "w" in (op1, op2):
                edges.add((t1, t2))
    return edges


def serial_order(nodes, edges):
    """위상 정렬. 들어오는 간선이 없는 정점을 차례로 뗀다. 남으면 사이클이 있다."""
    nodes, edges, order = set(nodes), set(edges), []
    while nodes:
        free = sorted(n for n in nodes if not any(b == n for _, b in edges))
        if not free:
            return None
        order.append(free[0])
        nodes.discard(free[0])
        edges = {(a, b) for a, b in edges if a != free[0]}
    return order


def run_lost_update(ops, programs, a):
    """각 트랜잭션은 읽은 값을 지역 변수에 두었다가 계산 결과를 쓴다."""
    local = {}
    for t, op, _ in ops:
        if op == "r":
            local[t] = a
        else:
            a = programs[t](local[t])
    return a


results = {}
for name, text in SCHEDULES.items():
    ops = parse(text)
    edges = precedence_graph(ops)
    order = serial_order({t for t, _, _ in ops}, edges)
    results[name[:2]] = (sorted(edges), order)
    verdict = "직렬 가능, 동등한 직렬 순서 " + " → ".join(f"T{t}" for t in order) if order else "사이클: 직렬 가능하지 않다"
    print(f"{name:10s} 간선 {['T%d→T%d' % e for e in sorted(edges)]}  {verdict}")

s3 = parse(SCHEDULES["S3 갱신 손실"])
got = run_lost_update(s3, PROGRAMS, INITIAL_A)
serial = [run_lost_update(parse(s), PROGRAMS, INITIAL_A) for s in ("r1(A) w1(A) r2(A) w2(A)", "r2(A) w2(A) r1(A) w1(A)")]
print(f"S3 실행: A = {INITIAL_A} → {got}   직렬 실행이면 {serial[0]} (T1;T2) 또는 {serial[1]} (T2;T1)")

assert results["S1"] == ([(1, 2)], [1, 2]) and results["S2"] == ([(1, 2)], [1, 2])
assert results["S3"] == ([(1, 2), (2, 1)], None)
assert results["S4"] == ([(1, 2), (2, 3)], [1, 2, 3])
assert got == 130 and serial == [180, 180]
print("PASS S2·S4 는 충돌 직렬 가능, S3 은 사이클이 있고 갱신 50 이 사라진다")
