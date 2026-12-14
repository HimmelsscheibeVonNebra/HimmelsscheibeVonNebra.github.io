from itertools import combinations
vertices=set(range(4))
edges=[{0,1},{1,2},{2,3}]
for pair in combinations(sorted(vertices),2):
    s=set(pair)
    independent=not any(e<=s for e in edges)
    cover=all(e & (vertices-s) for e in edges)
    assert independent==cover
    print(pair,independent,sorted(vertices-s))
