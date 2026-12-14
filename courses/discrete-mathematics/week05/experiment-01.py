from math import comb
items, size = 6, 3
print(comb(items, size), "=", comb(items - 1, size - 1), "+", comb(items - 1, size))
