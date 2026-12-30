# 13주차 종합 실습 · 트리 판정, 절단의 최소 간선, Kruskal과 전수 검사
from itertools import combinations, permutations, product

TRIANGLE = [(1, "A", "B"), (2, "B", "C"), (4, "A", "C")]        # 실험 1~3 · 판서 예제
LEFT = {"A"}                                                    # 실험 2 · 절단의 왼쪽
NETWORK = [(1, "A", "C"), (2, "D", "E"), (3, "A", "B"), (4, "B", "C"), (5, "C", "D"), (6, "B", "D"), (7, "B", "E")]


def cost(edges):
    return sum(e[0] for e in edges)


def components(vertices, edges):                                # 정점 집합들을 합쳐 연결 성분을 만든다
    groups = [{v} for v in vertices]
    for _, u, v in edges:
        a, b = (next(g for g in groups if x in g) for x in (u, v))
        if a is not b:
            groups.remove(b)
            a |= b
    return groups


def is_tree(vertices, edges):                                   # 연결 + 간선 n-1개
    return len(components(vertices, edges)) == 1 and len(edges) == len(vertices) - 1


def kruskal(vertices, edges, trace=False):
    chosen = []
    for w, u, v in sorted(edges):
        side = next(g for g in components(vertices, chosen) if u in g)
        accept = v not in side                                  # 서로 다른 성분을 이을 때만 받는다
        if trace:
            why = "절단의 최소 교차 간선" if accept else "두 끝이 같은 성분이라 순환"
            print(f"  {u}{v}={w} {'받음' if accept else '버림'}  {u}의 성분 {{{','.join(sorted(side))}}}: {why}")
        if accept:
            chosen.append((w, u, v))
    return chosen


def names(edges):
    return " ".join(f"{u}{v}={w}" for w, u, v in edges)


def brute(vertices, edges):                                     # 간선 n-1개를 고르는 모든 방법 중 트리의 최소 비용
    return min(cost(t) for t in combinations(edges, len(vertices) - 1) if is_tree(vertices, t))


print("[1] 간선을 빼면")
for removed in ((), ("AC",), ("AC", "BC")):
    now = [e for e in TRIANGLE if e[1] + e[2] not in removed]
    print(f"  {names(now)}: 간선 {len(now)}, 성분 {len(components('ABC', now))}, 트리 {is_tree('ABC', now)}")
print("[2] 절단을 건너는 간선")
for left in (LEFT, {"B"}, {"C"}):
    crossing = sorted(e for e in TRIANGLE if (e[1] in left) != (e[2] in left))
    print(f"  {{{','.join(sorted(left))}}} | {{{','.join(sorted(set('ABC') - left))}}}: 후보 {names(crossing)} / 최소 {names(crossing[:1])}")
print("[3] 삼각형의 신장 트리 전부")
for selected in combinations(TRIANGLE, 2):
    print(f"  {names(selected)}  비용 {cost(selected)}")

print("[4] Kruskal 추적 (정점 5개)")
tree = kruskal("ABCDE", NETWORK, trace=True)
spanning = sum(is_tree("ABCDE", t) for t in combinations(NETWORK, 4))
print(f"  선택 {names(tree)}, 비용 {cost(tree)} / 신장 트리 {spanning}개의 최소 비용 {brute('ABCDE', NETWORK)}")
assert is_tree("ABCDE", tree) and cost(tree) == brute("ABCDE", NETWORK), "Kruskal의 결과가 최소 신장 트리가 아니다"
assert cost(kruskal("ABC", TRIANGLE)) == brute("ABC", TRIANGLE)
pairs = list(combinations("ABCD", 2))
trees = [t for t in combinations(range(6), 3) if is_tree("ABCD", [(0, *pairs[i]) for i in t])]
for weights in product((1, 2), repeat=6):
    picked = kruskal("ABCD", [(w, *p) for w, p in zip(weights, pairs)])
    assert cost(picked) == min(sum(weights[i] for i in t) for t in trees)
print(f"  정점 4개 완전 그래프: 비용 1, 2의 배정 64가지 모두 신장 트리 {len(trees)}개의 최솟값과 일치")

print("[5] 거짓 주장 '가장 가벼운 n-1개를 고르면 최소 신장 트리다'의 반례 찾기")
ranked = (sorted((w, *p) for w, p in zip(ws, pairs)) for ws in permutations(range(1, 7)))
tried, edges = next((i, e) for i, e in enumerate(ranked, 1) if not is_tree("ABCD", e[:3]))
right = kruskal("ABCD", edges)
print(f"  {tried}번째 배정: 가벼운 3개 {names(edges[:3])}만으로는 성분 {len(components('ABCD', edges[:3]))}개, 비용 {cost(edges[:3])}")
print(f"  최소 신장 트리 {names(right)}, 비용 {cost(right)}")
assert not is_tree("ABCD", edges[:3]) and cost(right) > cost(edges[:3])
print("PASS Kruskal은 전수 검사와 같은 비용을 내고, 가벼운 순서만으로는 트리가 되지 않는다")
