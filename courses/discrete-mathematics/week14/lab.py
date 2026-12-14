# %% 1단계 · 완화 순서 추적
edges = [("A","B",2),("A","C",5),("C","B",-4)]
d = {"A":0,"B":float("inf"),"C":float("inf")}
for u,v,w in edges:
    d[v] = min(d[v],d[u]+w)
    print((u,v), dict(d))

# %% 2단계 · 도달 불가능 상태
edges = [(0,1,2),(2,3,-10)]
d = [0,float("inf"),float("inf"),float("inf")]
for _ in range(len(d)-1):
    for u,v,w in edges:
        d[v] = min(d[v],d[u]+w)
print(d)

# %% 3단계 · 최단 거리 증명서
edges = [("A","B",2),("A","C",5),("C","B",-4)]
for values in ({"A":0,"B":1,"C":5},{"A":0,"B":2,"C":5}):
    violations = [(u,v) for u,v,w in edges if values[v]>values[u]+w]
    print(values, "위반", violations)
