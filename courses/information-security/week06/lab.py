# 6주차 실습: 확장 유클리드 호제법과 빠른 모듈러 거듭제곱
PAIRS = [(240, 46), (3120, 17)]
POWERS = [(4, 13, 497), (65, 17, 3233)]


def egcd(a, b, trace=False):
    """gcd(a, b) 와 a*x + b*y = gcd 인 x, y 를 구한다."""
    r0, r1, x0, x1, y0, y1 = a, b, 1, 0, 0, 1
    while r1:
        q = r0 // r1
        if trace:
            print(f"{r0:>5} = {q:>3} x {r1:>4} + {r0 - q * r1:>4}    x={x1:>4} y={y1:>4}")
        r0, r1 = r1, r0 - q * r1
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    return r0, x0, y0


def modinv(a, n):
    g, x, _ = egcd(a, n)
    if g != 1:
        raise ValueError(f"{a} 는 mod {n} 에서 역원이 없다 (gcd={g})")
    return x % n


def modexp(base, exponent, modulus, trace=False):
    """제곱-곱 방식: 지수의 비트를 위에서부터 읽는다."""
    result, multiplications = 1, 0
    for bit in bin(exponent)[2:]:
        result = result * result % modulus
        multiplications += 1
        if bit == "1":
            result = result * base % modulus
            multiplications += 1
        if trace:
            print(f"  비트 {bit}  결과 {result}")
    return result, multiplications


for a, b in PAIRS:
    print(f"gcd({a}, {b}) 의 나눗셈 과정")
    g, x, y = egcd(a, b, trace=True)
    print(f"  gcd = {g} = {a} x ({x}) + {b} x ({y})")
    assert a * x + b * y == g

assert egcd(240, 46) == (2, -9, 47)
assert modinv(17, 3120) == 2753 and 17 * 2753 % 3120 == 1
print("17 의 mod 3120 역원:", modinv(17, 3120))
try:
    modinv(46, 240)
    raise AssertionError("역원이 없어야 한다")
except ValueError as e:
    print("역원 없음:", e)

for base, exponent, modulus in POWERS:
    print(f"{base}^{exponent} mod {modulus}  (지수의 이진수 {exponent:b})")
    value, count = modexp(base, exponent, modulus, trace=True)
    print(f"  = {value}, 곱셈 {count}번 (하나씩 곱하면 {exponent - 1}번)")
    assert value == pow(base, exponent, modulus)

assert modexp(4, 13, 497) == (445, 7)
assert modexp(65, 17, 3233) == (2790, 7)
assert modexp(3, 2 ** 64, 1000003)[1] == 66
print("PASS gcd(240,46)=2, 17의 역원 2753, 4^13 mod 497=445, 65^17 mod 3233=2790")
