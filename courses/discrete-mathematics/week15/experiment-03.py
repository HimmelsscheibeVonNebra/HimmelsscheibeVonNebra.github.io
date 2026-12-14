edges = [(0,1),(1,2),(2,0),(2,3),(3,4),(4,5),(5,3)]
trail = [2,0,1,2,3,4,5,3]
normalize = lambda pairs: sorted(tuple(sorted(pair)) for pair in pairs)
assert normalize(zip(trail,trail[1:])) == normalize(edges)
print(trail, "모든 간선을 한 번씩 사용")
