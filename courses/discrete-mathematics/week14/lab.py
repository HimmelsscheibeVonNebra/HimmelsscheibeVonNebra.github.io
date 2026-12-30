# 14주차 종합 실습 · 완화 추적, Bellman-Ford와 Dijkstra, 음수 간선의 반례
from itertools import permutations, product

INF = float("inf")
NEGATIVE = [("A", "B", 2), ("A", "C", 5), ("C", "B", -4)]       # 실험 1, 3 · 판서 예제
SEPARATED = [(0, 1, 2), (2, 3, -10)]                            # 실험 2
ROADS = [("S", "A", 4), ("S", "B", 1), ("B", "A", 2), ("A", "C", 1), ("B", "C", 5), ("C", "D", 3)]
WEIGHTS = (-2, -1, 1, 2, 3)                                     # 전수 검사에 쓰는 간선 비용


def show(d):
    return " ".join(f"{v}:{'∞' if x == INF else x}" for v, x in d.items())


def bellman_ford(edges, start, vertices):                       # 거리와, n번째 반복에서도 줄어드는 간선
    d = {v: 0 if v == start else INF for v in vertices}
    for _ in range(len(vertices) - 1):
        for u, v, w in edges:
            d[v] = min(d[v], d[u] + w)
    return d, [(u, v) for u, v, w in edges if d[v] > d[u] + w]


def dijkstra(edges, start, vertices, trace=False):              # 확정한 정점은 다시 고치지 않는다
    d, done = {v: 0 if v == start else INF for v in vertices}, []
    while rest := [v for v in vertices if v not in done and d[v] < INF]:
        u = min(rest, key=d.get)
        done.append(u)
        for a, v, w in edges:
            if a == u and v not in done:
                d[v] = min(d[v], d[u] + w)
        if trace:
            print(f"  {u} 확정 ({d[u]})  {show(d)}")
    return d


def by_paths(edges, start, vertices):                           # 독립 검산: 단순 경로를 모두 나열한 최소 비용
    weight, result = {(u, v): w for u, v, w in edges}, {start: 0}
    for goal in (v for v in vertices if v != start):
        middle = [v for v in vertices if v not in (start, goal)]
        routes = [(start, *m, goal) for k in range(len(middle) + 1) for m in permutations(middle, k)]
        result[goal] = min(sum(weight.get(e, INF) for e in zip(r, r[1:])) for r in routes)
    return result


print("[1] 간선을 목록 순서로 한 번씩 완화")
d = {"A": 0, "B": INF, "C": INF}
for u, v, w in NEGATIVE:
    old, d[v] = d[v], min(d[v], d[u] + w)
    print(f"  {u}→{v}={w:2d}  {show(d)}  {'줄어듦' if d[v] < old else '그대로'}")
assert d == by_paths(NEGATIVE, "A", "ABC")
print("[2] 도달할 수 없는 성분:", show(bellman_ford(SEPARATED, 0, range(4))[0]))
print("[3] 거리 후보 검사")
for values in ({"A": 0, "B": 1, "C": 5}, {"A": 0, "B": 2, "C": 5}):
    print(f"  {show(values)}  위반 {[u + '→' + v for u, v, w in NEGATIVE if values[v] > values[u] + w]}")

print("[4] 비음수 그래프의 Dijkstra")
V = "SABCD"
fast, (slow, extra) = dijkstra(ROADS, "S", V, trace=True), bellman_ford(ROADS, "S", V)
assert fast == slow == by_paths(ROADS, "S", V) and not extra, f"Dijkstra {show(fast)} / Bellman-Ford {show(slow)}"

arcs, count, wrong = [("A", "B"), ("A", "C"), ("B", "C"), ("C", "B")], {"정상": 0, "음수 순환": 0}, []
for ws in product(WEIGHTS, repeat=4):
    edges = [(u, v, w) for (u, v), w in zip(arcs, ws)]
    d, extra = bellman_ford(edges[::-1], "A", "ABC")            # 목록을 뒤집어 간선 순서에 기대지 않는지 본다
    assert bool(extra) == (ws[2] + ws[3] < 0), f"음수 순환 판정이 틀렸다: {ws}"
    count["음수 순환" if extra else "정상"] += 1
    if not extra:
        assert d == by_paths(edges, "A", "ABC")
        if dijkstra(edges, "A", "ABC") != d:
            assert min(ws) < 0                                  # 비음수라면 틀린 적이 없어야 한다
            wrong.append((edges, show(dijkstra(edges, "A", "ABC")), show(d)))
print(f"  비용 배정 {sum(count.values())}가지: {count}, Bellman-Ford는 모두 경로 나열과 일치")

print(f"[5] 거짓 주장 '음수 순환만 없으면 Dijkstra도 맞다'의 반례 {len(wrong)}개")
assert wrong, "이 범위에는 반례가 없다"
edges, found, right = wrong[0]
print(f"  첫 반례 {' '.join(f'{u}→{v}={w}' for u, v, w in edges)}\n  Dijkstra {found} / 옳은 값 {right}")
print(f"  판서 예제도 반례: Dijkstra {show(dijkstra(NEGATIVE, 'A', 'ABC'))} / 옳은 값 {show(by_paths(NEGATIVE, 'A', 'ABC'))}")
assert dijkstra(NEGATIVE, "A", "ABC")["B"] == 2
print("PASS 비음수에서는 두 알고리즘이 같고, 음수 간선이 있으면 Dijkstra가 틀리는 예가 있다")
