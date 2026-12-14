# %% 1단계 · 파스칼 항등식
from math import comb
items, size = 6, 3
print(comb(items, size), "=", comb(items - 1, size - 1), "+", comb(items - 1, size))

# %% 2단계 · 세 조건의 중복
from itertools import product
words = list(product(range(2), repeat=5))
sets = [{w for w in words if w[i]} for i in (0, 2, 4)]
a, b, c = sets
assert len(a | b | c) == 3 * 16 - 3 * 8 + 4
print(len(a | b | c), "개; 여사건", len(set(words) - (a | b | c)))

# %% 3단계 · 하한이 있는 분배
from itertools import product
from math import comb
allocations = [xs for xs in product(range(1, 8), repeat=3) if sum(xs) == 7]
assert len(allocations) == comb(6, 2)
print(len(allocations), allocations[:4])
