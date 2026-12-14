def extended(a,b):
    if not b:
        return a,1,0
    gcd,x,y=extended(b,a%b)
    return gcd,y,x-(a//b)*y

for a,b in ((17,43),(12,18)):
    gcd,x,y=extended(a,b)
    assert a*x+b*y==gcd
    print(a,b,gcd,x,y)
