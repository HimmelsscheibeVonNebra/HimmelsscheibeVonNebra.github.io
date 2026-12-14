# %% 1단계 · 후보만 검사하기
edges={(0,1),(1,2),(2,3)}
for subset in ({0,2},{1,2}):
    bad=[edge for edge in sorted(edges) if set(edge)<=subset]
    print(subset,"독립",not bad,"위반",bad)

# %% 2단계 · 여집합을 통한 환원
from itertools import combinations
vertices=set(range(4))
edges=[{0,1},{1,2},{2,3}]
for pair in combinations(sorted(vertices),2):
    s=set(pair)
    independent=not any(e<=s for e in edges)
    cover=all(e & (vertices-s) for e in edges)
    assert independent==cover
    print(pair,independent,sorted(vertices-s))

# %% 3단계 · 검증과 탐색 비용
from math import comb
for n in (8,16,32):
    print(n,"후보 k=4",comb(n,4),"후보 k=n/2",comb(n,n//2),"최대 간선",comb(n,2))
