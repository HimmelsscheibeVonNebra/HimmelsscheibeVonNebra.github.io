# 11주차 종합 실습 · 차수 합, BFS의 큐와 거리 층, 비용이 다를 때의 반례
from collections import deque
from itertools import combinations, permutations, product

VERTICES, EDGES = "ABCD", [("A", "B"), ("B", "C")]              # 실험 1
GRAPH = {"A": "BC", "B": "AD", "C": "AD", "D": "BC"}            # 실험 2 · 마름모 (판서 예제)
PATHS = {"A-D": (1, 9), "A-B-D": (2, 4)}                        # 실험 3 · (간선 수, 비용)
MAX_WEIGHT = 3                                                  # 반례를 찾을 때 간선 비용의 최댓값

print("[1] 차수 불변식: 간선 하나가 차수를 양 끝에 1씩 더한다")
degrees = {v: 0 for v in VERTICES}
for u, v in EDGES:
    degrees[u] += 1
    degrees[v] += 1
    print(f"  {u}-{v} 추가 → {degrees}  합 {sum(degrees.values())}")
assert degrees == {v: sum(v in e for e in EDGES) for v in VERTICES}
assert sum(degrees.values()) == 2 * len(EDGES)


def bfs(graph, start, trace=False):
    queue, distance, parent = deque([start]), {start: 0}, {}
    while queue:
        vertex = queue.popleft()                                # 가장 먼저 들어온 정점
        for neighbor in graph[vertex]:
            if neighbor not in distance:
                distance[neighbor] = distance[vertex] + 1
                parent[neighbor] = vertex
                queue.append(neighbor)
        if trace:
            print(f"  {vertex} 꺼냄 (거리 {distance[vertex]})  큐 {[f'{v}:{distance[v]}' for v in queue]}")
    return distance, parent


def route(parent, goal):                                        # 부모를 거슬러 올라가 경로를 만든다
    path = [goal]
    while path[-1] in parent:
        path.append(parent[path[-1]])
    return path[::-1]


print("[2] BFS: 큐에 든 거리는 비내림차순이고 차이는 1 이하다")
distance, parent = bfs(GRAPH, "A", trace=True)
print("  거리", distance, " 부모", parent)
print("  A에서 D까지", "-".join(route(parent, "D")))
layers = [[v for v in distance if distance[v] == d] for d in range(max(distance.values()) + 1)]
print("  거리 층", layers)
assert all(abs(distance[u] - distance[v]) <= 1 for u in GRAPH for v in GRAPH[u]), "간선 양 끝의 거리 차이가 1보다 크다"

print("[3] 기준이 다르면 답이 다르다")
print("  간선 수 기준", min(PATHS, key=lambda p: PATHS[p][0]), "/ 비용 기준", min(PATHS, key=lambda p: PATHS[p][1]))


def shortest_by_paths(edges, goal):                             # 독립 검산: A에서 goal까지 단순 경로를 모두 나열
    lengths = [k + 1 for k in range(3) for mid in permutations(set("ABCD") - {"A", goal}, k)
               if all(frozenset(e) in edges for e in zip(("A",) + mid, mid + (goal,)))]
    return min(lengths, default=None)


print("[4] 정점 4개인 그래프 전부에서 BFS와 경로 나열을 비교")
checked, pairs = 0, [frozenset(p) for p in combinations("ABCD", 2)]
for size in range(len(pairs) + 1):
    for chosen in combinations(pairs, size):
        graph = {v: [w for w in "ABCD" if frozenset((v, w)) in chosen] for v in "ABCD"}
        d, _ = bfs(graph, "A")
        assert all(d.get(v) == shortest_by_paths(chosen, v) for v in "BCD"), f"BFS 거리가 틀린 그래프 {graph}"
        assert sum(map(len, graph.values())) == 2 * size
        checked += 1
    print(f"  간선 {size}개까지 누적 {checked:2d}개 일치")

print("[5] 거짓 주장 'BFS가 찾은 경로는 비용도 최소다'의 반례 찾기 (삼각형 A, B, D)")
bad = [w for w in product(range(1, MAX_WEIGHT + 1), repeat=3) if w[0] > w[1] + w[2]]
print(f"  비용 1~{MAX_WEIGHT}인 {MAX_WEIGHT ** 3}가지 중 반례 {len(bad)}개", bad[:1])
assert bad, "이 범위에는 반례가 없다. 주장이 참이라는 뜻은 아니다"
print("  A-D={}, A-B={}, B-D={}: BFS는 A-D를 고르지만 A-B-D가 더 싸다".format(*bad[0]))
assert checked == 64
print("PASS 그래프 64개에서 BFS 거리는 최소 간선 수와 같고, 비용이 다르면 반례가 있다")
