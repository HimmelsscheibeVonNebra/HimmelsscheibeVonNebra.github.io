from math import comb
for n in (8,16,32):
    print(n,"후보 k=4",comb(n,4),"후보 k=n/2",comb(n,n//2),"최대 간선",comb(n,2))
