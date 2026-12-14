from math import comb
for n in (4,5):
    print(n, "간선", comb(n,2), "상한", 3*n-6, "상한 위반", comb(n,2)>3*n-6)
