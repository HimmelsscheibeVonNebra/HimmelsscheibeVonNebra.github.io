from fractions import Fraction
from itertools import permutations

def records(values):
    return sum(value == max(values[:i + 1]) for i, value in enumerate(values))

n = 4
orders = list(permutations(range(n)))
average = Fraction(sum(map(records, orders)), len(orders))
assert average == sum(Fraction(1, i) for i in range(1, n + 1))
print("정확한 평균:", average)
