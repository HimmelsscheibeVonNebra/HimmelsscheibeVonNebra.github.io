# 15주차 종합 실습 · 평면성의 필요조건, 순환의 색칠 수, 오일러 회로 만들기
from itertools import combinations, product
from math import comb

COMPLETE = (4, 5)                                               # 실험 1 · 완전 그래프의 정점 수
CYCLES, COLORS = (3, 4, 5, 6), 2                                # 실험 2 · 순환의 길이와 색의 수
EDGES = [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 3)]
TRAIL = [2, 0, 1, 2, 3, 4, 5, 3]                                # 실험 3
CIRCUIT = list(combinations(range(5), 2))                       # 오일러 회로를 만들 그래프 · K5
TWO_TRIANGLES = [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3)]  # 판서 예제
CLAIM_N = 5                                                     # 반례를 찾을 정점 수


def colorings(n, edges, colors):                                # 이웃끼리 색이 다른 배정을 모두 나열
    return [c for c in product(range(colors), repeat=n) if all(c[u] != c[v] for u, v in edges)]


def uses_all(trail, edges):                                     # 경로가 모든 간선을 꼭 한 번씩 쓰는가
    def normalize(pairs):
        return sorted(tuple(sorted(p)) for p in pairs)
    return normalize(zip(trail, trail[1:])) == normalize(edges)


def euler_circuit(edges, trace=False):                          # 막힐 때까지 걷고, 남은 간선이 있는 곳에 끼워 넣는다
    unused, circuit = [set(e) for e in edges], [edges[0][0]]
    while spots := [i for i, v in enumerate(circuit) if any(v in e for e in unused)]:
        at, walk = spots[0], [circuit[spots[0]]]
        while step := next((e for e in unused if walk[-1] in e), None):
            unused.remove(step)
            walk += step - {walk[-1]}
        circuit[at:at + 1] = walk
        if trace:
            print(f"  {walk[0]}에서 걷기 {walk} → 전체 {circuit}, 남은 간선 {len(unused)}개")
        if walk[0] != walk[-1]:
            return None                                         # 출발점이 아닌 곳에서 막혔다
    return circuit if not unused else None                      # 남은 간선이 회로에 닿지 않으면 실패


def search_circuit(edges):                                      # 독립 검산: 가능한 걸음을 모두 시도
    def go(v, left):
        return v == edges[0][0] if not left else any(
            go(e[1] if e[0] == v else e[0], left[:i] + left[i + 1:]) for i, e in enumerate(left) if v in e)
    return go(edges[0][0], tuple(edges))


print("[1] 단순 평면 그래프의 필요조건 E ≤ 3V-6, 삼각형이 없으면 E ≤ 2V-4")
for name, v, e, bound in [(f"K{n}", n, comb(n, 2), 3 * n - 6) for n in COMPLETE] + [("K3,3", 6, 9, 12), ("K3,3", 6, 9, 8)]:
    print(f"  {name:5}V={v} E={e:2d} 상한 {bound:2d} → {'위반: 평면이 아니다' if e > bound else '통과: 결론 없음'}")
print(f"[2] 순환을 {COLORS}색으로 칠하는 방법")
for n in CYCLES:
    found = colorings(n, [(i, (i + 1) % n) for i in range(n)], COLORS)
    print(f"  길이 {n}: {len(found):2d}가지", found[:2])
    assert len(found) == (COLORS - 1) ** n + (-1) ** n * (COLORS - 1)   # 순환의 색칠 수 공식
print("[3] 주어진 경로 검사:", TRAIL, uses_all(TRAIL, EDGES))
assert uses_all(TRAIL, EDGES)

print("[4] 오일러 회로 만들기")
circuit = euler_circuit(CIRCUIT, trace=True)
assert circuit and circuit[0] == circuit[-1] and uses_all(circuit, CIRCUIT), "회로를 만들지 못했다"
print("  떨어진 두 삼각형:", euler_circuit(TWO_TRIANGLES), "/ 모든 걸음 시도:", search_circuit(TWO_TRIANGLES))
pairs, having = list(combinations(range(4), 2)), 0
graphs = [g for k in range(1, 7) for g in combinations(pairs, k)]
for g in graphs:
    made = euler_circuit(g)
    assert (made is not None) == search_circuit(g) and (made is None or uses_all(made, g))
    having += made is not None
print(f"  정점 4개인 그래프 {len(graphs)}개 중 회로가 있는 것 {having}개, 모든 걸음을 시도한 결과와 일치")

print("[5] 거짓 주장 '삼각형이 없으면 2색칠할 수 있다'의 반례를 간선이 적은 것부터 찾기")
pairs, tried, bad = list(combinations(range(CLAIM_N), 2)), 0, None
for g in (g for k in range(len(pairs) + 1) for g in combinations(pairs, k)):
    tried += 1
    if not any({(a, b), (b, c), (a, c)} <= set(g) for a, b, c in combinations(range(CLAIM_N), 3)):
        if not colorings(CLAIM_N, g, 2):                        # 삼각형이 없는데 2색칠도 없다
            bad = g
            break
print(f"  정점 {CLAIM_N}개, 그래프 {tried}개 확인 → {bad}")
assert bad, "이 크기에는 반례가 없다. 더 큰 그래프를 확인해야 한다"
print(f"  3색으로 칠하는 방법은 {len(colorings(CLAIM_N, bad, 3))}가지")
print("PASS 필요조건, 색칠 수, 오일러 회로를 전수 검사와 맞추고 반례로 길이 5인 순환을 찾았다")
