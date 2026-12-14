from itertools import product
from math import comb
allocations = [xs for xs in product(range(1, 8), repeat=3) if sum(xs) == 7]
assert len(allocations) == comb(6, 2)
print(len(allocations), allocations[:4])
