from collections import Counter
from itertools import product
counts=Counter(a+3*b for a,b in product(range(3),range(2)))
print(dict(sorted(counts.items())))
