# %% 1단계 · 곱의 법칙
from itertools import permutations
numbers = [p for p in permutations(range(10), 3) if p[0] != 0]
assert len(numbers) == 9 * 9 * 8
print("후보 수:", len(numbers))

# %% 2단계 · 순서와 조합
from itertools import combinations, permutations
people = "ABCDE"
print("역할 있음:", len(list(permutations(people, 2))))
print("역할 없음:", len(list(combinations(people, 2))))

# %% 3단계 · 비용 분해
from math import comb
vertices, size = 6, 3
print("후보", comb(vertices, size), "후보당 쌍", comb(size, 2),
      "전체 쌍 검사 상한", comb(vertices, size) * comb(size, 2))
