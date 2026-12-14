# %% 1단계 · 자료 표현 바꾸기
from collections import Counter
a, b = [1, 2, 2, 4], [2, 2, 3]
print("집합 교집합:", set(a) & set(b))
print("멀티셋 교집합:", Counter(a) & Counter(b))

# %% 2단계 · 치역과 충돌 구하기
from collections import defaultdict
buckets = defaultdict(list)
for key in range(9):
    buckets[key % 4].append(key)
print(dict(buckets), "최대 적재:", max(map(len, buckets.values())))

# %% 3단계 · 모든 작은 함수 열거
from itertools import product
functions = list(product(range(3), repeat=2))
print("전체", len(functions), "단사", sum(len(set(f)) == len(f) for f in functions),
      "전사", sum(len(set(f)) == 3 for f in functions))
