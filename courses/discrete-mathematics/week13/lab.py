from itertools import combinations, product

def colorable(vertices, edges, number_of_colors):
    return any(all(colors[u] != colors[v] for u, v in edges)
               for colors in product(range(number_of_colors), repeat=vertices))

triangle = [(0, 1), (1, 2), (2, 0)]
square = [(0, 1), (1, 2), (2, 3), (3, 0)]
assert len(list(combinations(range(5), 2))) > 3 * 5 - 6
assert not colorable(3, triangle, 2)
assert colorable(3, triangle, 3)
assert colorable(4, square, 2)
print("PASS 평면성 간선 상한과 정점 색칠")
