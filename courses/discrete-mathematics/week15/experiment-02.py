from itertools import product
for n in (3,4):
    witnesses = [c for c in product(range(2),repeat=n) if all(c[i]!=c[(i+1)%n] for i in range(n))]
    print(n, witnesses)
