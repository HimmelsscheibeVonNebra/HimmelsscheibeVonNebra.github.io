from itertools import product
from math import comb

assert comb(4, 2) == comb(3, 1) + comb(3, 2)
allocations = [counts for counts in product(range(5), repeat=3) if sum(counts) == 4]
assert len(allocations) == comb(6, 2)
assert sum(all(counts) for counts in allocations) == 3
print("PASS 파스칼 항등식과 별과 막대")
