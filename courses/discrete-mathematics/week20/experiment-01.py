from itertools import combinations
vertices=range(5)
edges=[{0,leaf} for leaf in range(1,5)]
answer=next(candidate for k in range(6) for candidate in combinations(vertices,k)
            if all(edge.intersection(candidate) for edge in edges))
print("정확해",answer)
