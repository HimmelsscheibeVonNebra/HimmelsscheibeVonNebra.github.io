from math import gcd
a,b=252,105
original=gcd(a,b)
while b:
    a,b=b,a%b
    assert gcd(a,b)==original
    print(a,b)
