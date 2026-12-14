# %% 1단계 · 항의 쌍으로 계수 구하기
left,right=[1,1,1],[1,1]
degree=2
pairs=[(i,j) for i in range(len(left)) for j in range(len(right)) if i+j==degree]
print(pairs, "계수", sum(left[i]*right[j] for i,j in pairs))

# %% 2단계 · 합성곱 전체 구현
a,b=[1,1,1],[1,0,1]
result=[0]*(len(a)+len(b)-1)
for i,x in enumerate(a):
    for j,y in enumerate(b):
        result[i+j]+=x*y
assert result==[1,1,2,1,1]
print(result)

# %% 3단계 · 두 선택 집합 검산
from collections import Counter
from itertools import product
counts=Counter(a+3*b for a,b in product(range(3),range(2)))
print(dict(sorted(counts.items())))
