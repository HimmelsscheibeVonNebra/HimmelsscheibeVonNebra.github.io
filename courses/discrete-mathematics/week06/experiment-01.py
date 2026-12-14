from fractions import Fraction
from itertools import product
space = list(product(range(1, 7), repeat=2))
for sample in (space, [pair for pair in space if pair[0] == 1]):
    print("표본", len(sample), "확률", Fraction(sum(sum(pair) == 7 for pair in sample), len(sample)))
