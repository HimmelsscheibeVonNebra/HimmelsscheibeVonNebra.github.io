# %% 1단계 · 조건부 표본공간
from fractions import Fraction
from itertools import product
space = list(product(range(1, 7), repeat=2))
for sample in (space, [pair for pair in space if pair[0] == 1]):
    print("표본", len(sample), "확률", Fraction(sum(sum(pair) == 7 for pair in sample), len(sample)))

# %% 2단계 · 갱신 횟수의 완전 열거
from fractions import Fraction
from itertools import permutations

def records(values):
    return sum(value == max(values[:i + 1]) for i, value in enumerate(values))

n = 4
orders = list(permutations(range(n)))
average = Fraction(sum(map(records, orders)), len(orders))
assert average == sum(Fraction(1, i) for i in range(1, n + 1))
print("정확한 평균:", average)

# %% 3단계 · 시뮬레이션과 오차
from random import Random
rng = Random(42)
n = 20
for trials in (20, 200, 2000):
    total = 0
    for _ in range(trials):
        sequence = rng.sample(range(n), n)
        maximum = -1
        for value in sequence:
            if value > maximum:
                total += 1
                maximum = value
    print(trials, round(total / trials, 3), "이론", round(sum(1 / i for i in range(1, n+1)), 3))
