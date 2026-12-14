# %% 1단계 · 차수 불변식
vertices = "ABCD"
edges = [("A","B"),("B","C")]
degrees = {v:sum(v in e for e in edges) for v in vertices}
assert sum(degrees.values()) == 2*len(edges)
print(degrees)

# %% 2단계 · 큐와 거리 층
from collections import deque
graph = {"A":"BC","B":"AD","C":"AD","D":"BC"}
queue, distance, parent = deque("A"), {"A":0}, {}
while queue:
    vertex = queue.popleft()
    for neighbor in graph[vertex]:
        if neighbor not in distance:
            distance[neighbor] = distance[vertex] + 1
            parent[neighbor] = vertex
            queue.append(neighbor)
    print(vertex, list(queue))
print(distance, parent)

# %% 3단계 · 가중치가 다를 때
paths = {"A-D":(1,9), "A-B-D":(2,4)}
print("간선 수 기준", min(paths,key=lambda p:paths[p][0]))
print("비용 기준", min(paths,key=lambda p:paths[p][1]))
