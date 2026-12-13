def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


vertices = 'ABCD'
edges = ['AB', 'BC']
degree = [sum(vertex in edge for edge in edges) for vertex in vertices]
check(degree, [1, 2, 1, 0])
check(sum(degree), 2 * len(edges))
