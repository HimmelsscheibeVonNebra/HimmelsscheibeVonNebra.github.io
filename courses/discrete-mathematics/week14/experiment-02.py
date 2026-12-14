edges = [(0,1,2),(2,3,-10)]
d = [0,float("inf"),float("inf"),float("inf")]
for _ in range(len(d)-1):
    for u,v,w in edges:
        d[v] = min(d[v],d[u]+w)
print(d)
