def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from math import gcd
a, b = 252, 105
remainders = []
while b:
    a, b = b, a % b
    remainders.append(b)
check((remainders, a), ([42, 21, 0], gcd(252, 105)))
