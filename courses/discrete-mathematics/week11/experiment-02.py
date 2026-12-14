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
