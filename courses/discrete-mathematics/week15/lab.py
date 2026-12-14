# %% 1단계 · 평면성 필요조건
from math import comb
for n in (4,5):
    print(n, "간선", comb(n,2), "상한", 3*n-6, "상한 위반", comb(n,2)>3*n-6)

# %% 2단계 · 홀수와 짝수 순환 색칠
from itertools import product
for n in (3,4):
    witnesses = [c for c in product(range(2),repeat=n) if all(c[i]!=c[(i+1)%n] for i in range(n))]
    print(n, witnesses)

# %% 3단계 · 간선 한 번씩 사용 검증
edges = [(0,1),(1,2),(2,0),(2,3),(3,4),(4,5),(5,3)]
trail = [2,0,1,2,3,4,5,3]
normalize = lambda pairs: sorted(tuple(sorted(pair)) for pair in pairs)
assert normalize(zip(trail,trail[1:])) == normalize(edges)
print(trail, "모든 간선을 한 번씩 사용")
