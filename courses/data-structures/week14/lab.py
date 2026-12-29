# 14주차 · 위상 정렬(큐), 크루스칼(서로소 집합), 다익스트라(힙)
import heapq
from collections import deque
COURSES = ["프로그래밍", "자료구조", "알고리즘", "운영체제"]
PREREQ = [(0, 1), (1, 2), (1, 3)]                           # (먼저, 나중)
NAMES = "ABCD"
UNDIRECTED = [(0, 1, 1), (1, 2, 2), (0, 2, 3), (2, 3, 4)]   # 크루스칼: AB1, BC2, AC3, CD4
DIRECTED = [(0, 1, 4), (0, 2, 1), (2, 1, 1), (1, 3, 2)]     # 다익스트라: A→B4, A→C1, C→B1, B→D2

def topo_sort(n, edges):            # 들어오는 간선 수가 0 인 정점부터 처리한다
    out = [[b for a, b in edges if a == u] for u in range(n)]
    indeg = [sum(1 for a, b in edges if b == v) for v in range(n)]
    q, order = deque(v for v in range(n) if indeg[v] == 0), []
    while q:
        u = q.popleft()
        order.append(u)
        for w in out[u]:
            indeg[w] -= 1
            if indeg[w] == 0:
                q.append(w)
    return order                    # 길이가 n 보다 짧으면 순환이 있다

def dsu_find(parent, x):
    if parent[x] != x:
        parent[x] = dsu_find(parent, parent[x])         # 대표를 찾으며 경로를 짧게 만든다
    return parent[x]

def kruskal(n, edges):
    parent, total = list(range(n)), 0
    for a, b, w in sorted(edges, key=lambda e: e[2]):   # 가벼운 간선부터
        ra, rb = dsu_find(parent, a), dsu_find(parent, b)
        if ra != rb:                                    # 두 끝이 다른 묶음일 때만 고른다
            parent[ra] = rb
            total += w
        print(f"  크루스칼 {NAMES[a]}{NAMES[b]} (가중치 {w}): {'채택' if ra != rb else '거절 (이미 같은 묶음)'}")
    return total

def dijkstra(n, edges, start):
    out = [[(b, w) for a, b, w in edges if a == u] for u in range(n)]
    dist, parent, stale = [None] * n, [-1] * n, []
    dist[start], heap = 0, [(0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:                                 # 이미 더 짧은 거리로 확정된 낡은 항목
            stale.append((d, NAMES[u]))
            continue
        print(f"  다익스트라 {NAMES[u]} 확정, 거리 {d}")
        for w, cost in out[u]:
            if dist[w] is None or d + cost < dist[w]:
                dist[w], parent[w] = d + cost, u
                heapq.heappush(heap, (d + cost, w))
    return dist, parent, stale

order = topo_sort(len(COURSES), PREREQ)
print("수강 순서:", " -> ".join(COURSES[i] for i in order))
cyclic = topo_sort(len(COURSES), PREREQ + [(2, 0)])
print(f"알고리즘 -> 프로그래밍 을 더하면 처리된 과목 {len(cyclic)}개 (순환)")
assert order == [0, 1, 2, 3] and len(cyclic) < len(COURSES)
tree = [0, 0, 0, 2, 0, 4, 4, 6]                         # 7 -> 6 -> 4 -> 0
assert dsu_find(tree, 7) == 0 and tree == [0, 0, 0, 2, 0, 4, 0, 0]
total = kruskal(4, UNDIRECTED)
dist, parent, stale = dijkstra(4, DIRECTED, 0)
path, v = [], 3
while v != -1:                                          # 부모를 거꾸로 따라간 뒤 뒤집는다
    path.append(NAMES[v])
    v = parent[v]
print(f"최소 신장 트리 비용 {total}, 거리 {dist}, 부모 {parent}\n건너뛴 낡은 항목 {stale}, D 까지의 경로 {' -> '.join(reversed(path))}")
assert total == 7 and dist == [0, 2, 1, 4] and parent == [-1, 2, 0, 1]
assert stale == [(4, "B")] and path[::-1] == ["A", "C", "B", "D"]
print(f"PASS 위상 순서 {len(order)}과목, 최소 신장 트리 {total}, 최단 거리 {dist} (낡은 항목 {len(stale)}번 건너뜀)")
