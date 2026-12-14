edges = [("A","B",2),("A","C",5),("C","B",-4)]
d = {"A":0,"B":float("inf"),"C":float("inf")}
for u,v,w in edges:
    d[v] = min(d[v],d[u]+w)
    print((u,v), dict(d))
