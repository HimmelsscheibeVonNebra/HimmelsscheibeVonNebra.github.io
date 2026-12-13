from itertools import combinations

def maximum_size(edges):
    return max(
        len(chosen)
        for size in range(len(edges) + 1)
        for chosen in combinations(edges, size)
        if len({a for a, _ in chosen}) == len({b for _, b in chosen}) == size
    )

edges = [("A", "x"), ("B", "x")]
assert maximum_size(edges) == 1
assert maximum_size(edges + [("B", "y")]) == 2
print("PASS 극대와 최대 매칭 비교")
