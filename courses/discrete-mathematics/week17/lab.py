# %% 1단계 · 나머지 전이
from math import gcd
a,b=252,105
original=gcd(a,b)
while b:
    a,b=b,a%b
    assert gcd(a,b)==original
    print(a,b)

# %% 2단계 · 베주 계수 구하기
def extended(a,b):
    if not b:
        return a,1,0
    gcd,x,y=extended(b,a%b)
    return gcd,y,x-(a//b)*y

for a,b in ((17,43),(12,18)):
    gcd,x,y=extended(a,b)
    assert a*x+b*y==gcd
    print(a,b,gcd,x,y)

# %% 3단계 · 역원 존재 판정
for a,modulus in ((17,43),(6,15)):
    inverses = [x for x in range(modulus) if a*x % modulus == 1]
    print(a,modulus,inverses)
