# 12주차 종합 실습 · 위상 순서를 세 방법으로 구하고 순환을 증명서로 검사한다
import random
from graphlib import TopologicalSorter
from itertools import combinations, permutations

EDGES = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")]        # 실험 1, 2 · 판서 예제
BACK_EDGE = ("D", "A")                                          # 실험 3 · 이 간선을 더하면 순환이 생긴다
ROUTES = ("ABDA", "ABCA", "ABD")                                # 실험 3 · 순환 후보
SEED, SAMPLES = 12, 150


def all_orders(vertices, edges):                                # 독립 검산: 모든 간선이 앞에서 뒤로 향하는 순열
    return ["".join(p) for p in permutations(vertices) if all(p.index(u) < p.index(v) for u, v in edges)]


def kahn(vertices, edges, trace=False):                         # 진입차수 0인 정점을 하나씩 제거
    order, indegree = [], {v: sum(e[1] == v for e in edges) for v in vertices}
    while ready := [v for v in vertices if v not in order and indegree[v] == 0]:
        u = ready[0]
        if trace:
            print(f"  진입차수 {indegree}  후보 {ready} → {u} 제거")
        order.append(u)
        for a, b in edges:
            indegree[b] -= a == u                               # u에서 나가는 간선을 지운다
    return "".join(order)


def dfs(vertices, edges):                                       # 방문 순서, 완료의 역순, 순환 여부
    state, visited, finished, cyclic = {}, [], [], False

    def visit(u):
        nonlocal cyclic
        state[u] = "탐색 중"
        visited.append(u)
        for v in (b for a, b in edges if a == u):
            if v not in state:
                visit(v)
            elif state[v] == "탐색 중":
                cyclic = True
        state[u] = "완료"
        finished.append(u)

    for v in vertices:
        if v not in state:
            visit(v)
    return "".join(visited), "".join(finished[::-1]), cyclic


V = "".join(sorted({v for e in EDGES for v in e}))
orders, CYCLIC = all_orders(V, EDGES), EDGES + [BACK_EDGE]
print(f"[1] 순열 전부에서 고른 위상 순서 {len(orders)}개: {orders}")
print("[2] 진입차수가 0인 정점부터 제거")
order, (visited, topo, cyclic) = kahn(V, EDGES, trace=True), dfs(V, EDGES)
print(f"  제거 순서 {order} / DFS 방문 {visited}, 완료의 역순 {topo}, 순환 {cyclic}")
assert {order, topo} <= set(orders), f"순환이 있으면 순서가 없다: 제거된 정점 '{order}'"
library = TopologicalSorter({v: [a for a, b in EDGES if b == v] for v in V})
print("  graphlib이 준 순서도 모든 제약을 만족:", "".join(library.static_order()) in orders)

print(f"[3] {BACK_EDGE[0]}→{BACK_EDGE[1]} 추가 후 순환 증명서 검사")
for r in ROUTES:
    closed, missing = r[0] == r[-1], [a + b for a, b in zip(r, r[1:]) if (a, b) not in CYCLIC]
    print(f"  {r:5} 닫힘 {closed!s:5} 없는 간선 {missing} → {closed and not missing}")
print("  진입차수 제거가 처리한 정점:", kahn(V, CYCLIC) or "없음", "/ DFS 순환", dfs(V, CYCLIC)[2])

print("[4] 정점 3개인 유향 그래프 전부와 정점 4개인 무작위 그래프에서 비교")
rng = random.Random(SEED)
graphs = [("ABC", c) for k in range(7) for c in combinations(list(permutations("ABC", 2)), k)]
graphs += [("ABCD", [a for a in permutations("ABCD", 2) if rng.random() < 0.3]) for _ in range(SAMPLES)]
acyclic, wrong = 0, []
for vertices, g in graphs:
    truth, (seen, topo, cyclic) = all_orders(vertices, g), dfs(vertices, g)
    assert cyclic == (not truth), f"DFS의 순환 판정이 틀렸다: {[a + b for a, b in g]}"
    assert (kahn(vertices, g) in truth) == bool(truth) and (not truth or topo in truth)
    acyclic += bool(truth)
    wrong += [([a + "→" + b for a, b in g], seen, topo)] if truth and seen not in truth else []
print(f"  {len(graphs)}개 중 순환 없음 {acyclic}개, 두 알고리즘과 순열 검사가 모두 일치")
print(f"[5] 거짓 주장 'DFS 방문 순서가 위상 순서다'의 반례 {len(wrong)}개")
for g, seen, topo in (wrong[0], next(c for c in wrong if len(c[0]) == 3 and c[1][0] == c[2][0])):
    print(f"  {g}  방문 순서 {seen} 위반 {[e for e in g if seen.index(e[0]) > seen.index(e[2])]}, 완료의 역순 {topo}는 옳다")
print(f"PASS 위상 순서와 순환 판정을 그래프 {len(graphs)}개에서 순열 전수 검사로 확인했다")
