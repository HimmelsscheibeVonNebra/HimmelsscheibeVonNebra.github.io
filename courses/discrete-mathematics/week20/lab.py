def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from itertools import combinations, product
edges = list(combinations(range(4), 2))
graphs = [[edge for edge, chosen in zip(edges, choices) if chosen] for choices in product(range(2), repeat=len(edges))]
check(len(graphs), 64)
check(all(sum(sum(v in edge for edge in graph) for v in range(4)) == 2 * len(graph) for graph in graphs), True)
