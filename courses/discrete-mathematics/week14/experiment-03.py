edges = [("A","B",2),("A","C",5),("C","B",-4)]
for values in ({"A":0,"B":1,"C":5},{"A":0,"B":2,"C":5}):
    violations = [(u,v) for u,v,w in edges if values[v]>values[u]+w]
    print(values, "위반", violations)
