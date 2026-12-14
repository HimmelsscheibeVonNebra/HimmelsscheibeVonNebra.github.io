# %% 1단계 · 정확해 기준 만들기
from itertools import combinations
vertices=range(5)
edges=[{0,leaf} for leaf in range(1,5)]
answer=next(candidate for k in range(6) for candidate in combinations(vertices,k)
            if all(edge.intersection(candidate) for edge in edges))
print("정확해",answer)

# %% 2단계 · 근사해와 독립 간선 하한
edges=[{0,1},{0,2},{0,3},{0,4}]
cover=set()
selected=[]
for edge in edges:
    if not edge & cover:
        selected.append(edge)
        cover.update(edge)
assert all(edge & cover for edge in edges)
print("근사해",sorted(cover),"선택 간선 하한",len(selected))

# %% 3단계 · 비교 실험과 평가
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
