def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


graph = {0: [1, 2], 1: [0, 2], 2: [0, 1, 3], 3: [2]}
seen = {0}
queue = [0]
tree = []
for vertex in queue:
    for neighbor in graph[vertex]:
        if neighbor not in seen:
            seen.add(neighbor)
            queue.append(neighbor)
            tree.append((vertex, neighbor))
check(tree, [(0, 1), (0, 2), (2, 3)])
