def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


groups = [{0, 1, 2}, {3, 4, 5}]
edges = [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3)]
check([sum(v in edge for edge in edges) for v in range(6)], [2] * 6)
check(all(any(set(edge) <= group for group in groups) for edge in edges), True)

def uses_each_edge_once(edges, trail):
    normalize = lambda u, v: tuple(sorted((u, v)))
    traversed = [normalize(u, v) for u, v in zip(trail, trail[1:])]
    return sorted(traversed) == sorted(normalize(u, v) for u, v in edges)


triangle = [(0, 1), (1, 2), (2, 0)]
check(uses_each_edge_once(triangle, [0, 1, 2, 0]), True)
check(uses_each_edge_once(triangle, [0, 1, 0, 2]), False)
