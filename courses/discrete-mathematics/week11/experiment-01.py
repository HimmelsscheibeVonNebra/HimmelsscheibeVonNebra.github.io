vertices = "ABCD"
edges = [("A","B"),("B","C")]
degrees = {v:sum(v in e for e in edges) for v in vertices}
assert sum(degrees.values()) == 2*len(edges)
print(degrees)
