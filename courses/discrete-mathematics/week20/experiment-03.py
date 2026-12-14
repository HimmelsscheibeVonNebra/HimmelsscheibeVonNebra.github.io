from itertools import combinations
cases={"별":[(0,1),(0,2),(0,3)],"경로":[(0,1),(1,2),(2,3)],"삼각형":[(0,1),(1,2),(2,0)]}
for name, pairs in cases.items():
    edges=[set(e) for e in pairs]
    vertices=sorted(set.union(*edges))
    optimum=next(k for k in range(len(vertices)+1)
                 if any(all(e.intersection(s) for e in edges) for s in combinations(vertices,k)))
    approximate=set()
    for e in edges:
        if not e & approximate:
            approximate |= e
    assert optimum<=len(approximate)<=2*optimum
    print(name,optimum,len(approximate),len(approximate)/optimum)
