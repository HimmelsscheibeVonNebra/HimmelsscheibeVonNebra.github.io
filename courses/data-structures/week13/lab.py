# 13주차 · 인접 리스트, 깊이 우선 탐색 두 가지, 너비 우선 탐색과 경로
from collections import deque
V = 6
EDGES = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (4, 5)]
START, GOAL = 0, 5

def graph_build(v, edges):          # 양방향 간선은 양쪽 리스트에 한 번씩 넣는다
    adj = [[] for _ in range(v)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    return [sorted(row) for row in adj]             # 이웃은 번호가 작은 것부터

def graph_dfs(adj, u, seen, order, depth=0):        # 순환 버전: 들어갈 때 방문 표시
    seen[u] = True
    order.append(u)
    print("  " * depth + f"  {u} 방문")
    for w in adj[u]:
        if not seen[w]:
            graph_dfs(adj, w, seen, order, depth + 1)
    return order

def graph_dfs_stack(adj, start):                    # 스택 버전: 꺼낼 때 방문 표시
    seen, order, stack, skipped = [False] * len(adj), [], [start], 0
    while stack:
        u = stack.pop()
        if seen[u]:                                 # 이미 방문한 정점이 또 나오면 건너뛴다
            skipped += 1
            continue
        seen[u] = True
        order.append(u)
        stack += [w for w in reversed(adj[u]) if not seen[w]]   # 큰 번호부터 넣는다
        print(f"  {u} 방문, 스택 {stack}")
    return order, skipped

def graph_bfs(adj, start, show=True):               # 큐에 넣을 때 방문 표시, 거리와 부모 기록
    dist, parent, order, q = [-1] * len(adj), [-1] * len(adj), [], deque([start])
    dist[start] = 0
    while q:
        u = q.popleft()
        order.append(u)
        for w in adj[u]:
            if dist[w] < 0:
                dist[w], parent[w] = dist[u] + 1, u
                q.append(w)
        if show:
            print(f"  {u} 방문, 큐 {list(q)}")
    return order, dist, parent

adj = graph_build(V, EDGES)
nodes = sum(len(row) for row in adj)
print(f"이웃 목록 {adj}\n인접 행렬 {V * V}칸, 인접 리스트 노드 {nodes}개")
print("깊이 우선 탐색 (순환)")
dfs = graph_dfs(adj, START, [False] * V, [])
print("깊이 우선 탐색 (스택)")
dfs2, skipped = graph_dfs_stack(adj, START)
print("너비 우선 탐색")
bfs, dist, parent = graph_bfs(adj, START)
path, v = [], GOAL
while v != -1:                                      # 부모 배열을 거꾸로 따라간 뒤 뒤집는다
    path.append(v)
    v = parent[v]
print(f"DFS {dfs}, BFS {bfs}, 거리 {dist}, 경로 {' -> '.join(map(str, path[::-1]))}")
wide = graph_build(V + 2, EDGES + [(6, 7)])         # 외딴 정점 6-7 을 더한다
reach = graph_bfs(wide, START, show=False)[1]       # 탐색 한 번이 닿는 범위가 연결 요소 하나
print(f"정점 6-7 을 더하면 {START} 에서 닿지 않는 정점 {[u for u in range(V + 2) if reach[u] < 0]}, 스택 버전이 건너뛴 횟수 {skipped}")
assert adj[3] == [1, 2, 4] and (V * V, nodes) == (36, 12)
assert dfs == dfs2 == [0, 1, 3, 2, 4, 5] and bfs == [0, 1, 2, 3, 4, 5] and skipped == 1
assert dist == [0, 1, 1, 2, 3, 4] and path[::-1] == [0, 1, 3, 4, 5] and reach[6:] == [-1, -1]
print("PASS DFS 0,1,3,2,4,5 · BFS 거리 0,1,1,2,3,4 · 경로 0-1-3-4-5 · 6, 7 은 다른 연결 요소")
