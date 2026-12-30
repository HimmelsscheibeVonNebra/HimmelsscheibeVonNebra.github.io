# 17주차 종합 실습 · 나머지 전이, 베주 계수, 모듈러 역원
from math import gcd, log2

PAIR = (252, 105)                                               # 실험 1
BEZOUT = ((17, 43), (12, 18))                                   # 실험 2
INVERSES = ((17, 43), (6, 15))                                  # 실험 3 · (a, 법)
LIMIT = 30                                                      # 전수 검사할 수의 범위
MODULI = range(2, 16)                                           # 반례를 찾을 법의 범위


def common_divisors(a, b):                                      # 독립 검산: 1부터 하나씩 나누어 본다
    return [d for d in range(1, max(a, b) + 1) if a % d == b % d == 0]


def steps(a, b):
    return 0 if b == 0 else 1 + steps(b, a % b)


def extended(a, b):                                             # (최대공약수, x, y): ax + by = 최대공약수
    if not b:
        return a, 1, 0
    g, x, y = extended(b, a % b)
    return g, y, x - (a // b) * y


def bezout_table(a, b):                                         # 두 수를 늘 '원래 a의 몇 배 + 원래 b의 몇 배'로 적어 둔다
    old, now = (a, 1, 0), (b, 0, 1)
    print(f"  {a} = {a}×1 + {b}×0\n  {b} = {a}×0 + {b}×1")
    while now[0]:
        q = old[0] // now[0]
        old, now = now, tuple(s - q * t for s, t in zip(old, now))
        assert now[0] == a * now[1] + b * now[2]
        print(f"  {now[0]:2d} = {a}×({now[1]}) + {b}×({now[2]})   몫 {q}")
    return old


print("[1] 나머지로 바꾸어도 공약수의 집합은 그대로다")
a, b = PAIR
start = common_divisors(a, b)
while b:
    print(f"  {a} = {a // b}×{b} + {a % b}   ({b}, {a % b})의 공약수 {common_divisors(b, a % b)}")
    a, b = b, a % b
    assert common_divisors(a, b) == start
print(f"  최대공약수 {a}")

print("[2] 베주 계수")
for a, b in BEZOUT:
    g, x, y = extended(a, b)
    assert a * x + b * y == g == max(common_divisors(a, b))
    print(f"  {a}×({x}) + {b}×({y}) = {g}")
print("  법이 43일 때 계수를 줄마다 함께 계산하면")
y = bezout_table(43, 17)[2]
print(f"  17의 계수 {y} → 역원 {y % 43}, 검산 17×{y % 43} = {17 * (y % 43)} = {17 * (y % 43) // 43}×43 + 1")

print("[3] 역원을 열거로 찾기")
for a, m in INVERSES:
    print(f"  a={a}, 법 {m}: 최대공약수 {gcd(a, m)}, 역원 {[x for x in range(m) if a * x % m == 1]}")

print(f"[4] 1~{LIMIT}의 모든 쌍에서 확인")
first = {}
for a in range(1, LIMIT + 1):
    for b in range(1, LIMIT + 1):
        g, x, y = extended(a, b)
        assert g == max(common_divisors(a, b)) and a * x + b * y == g
        assert ([x % b] if g == 1 else []) == [k for k in range(b) if a * k % b == 1 % b]
        if a > b:
            assert steps(a, b) <= 2 * log2(a) + 1
            first.setdefault(steps(a, b), (a, b))
print(f"  {LIMIT ** 2}쌍: 최대공약수, 베주 등식, 역원이 열거와 일치")
print("  나눗셈 단계 수마다 처음 나오는 쌍", dict(sorted(first.items())))
print(f"  (1000, 500)은 {steps(1000, 500)}단계, (13, 8)은 {steps(13, 8)}단계: 큰 수가 늘 느린 것은 아니다")

print("[5] 거짓 주장 'ax와 ay의 나머지가 같으면 a를 지워 x와 y의 나머지도 같다'의 반례 찾기")
bad = [(m, a, x, y) for m in MODULI for a in range(1, m) for y in range(m) for x in range(y) if a * x % m == a * y % m]
assert bad, "이 범위에는 반례가 없다"
m, a, x, y = bad[0]
print(f"  첫 반례: 법 {m}에서 {a}×{x} = {a * x}, {a}×{y} = {a * y}의 나머지가 모두 {a * x % m}이지만 {x} ≠ {y}")
broken = sorted({b[0] for b in bad})
print(f"  반례가 있는 법 {broken}, 없는 법 {[m for m in MODULI if m not in broken]}")
print("PASS 나머지 전이, 베주 계수, 역원을 열거와 맞추고 약분의 반례를 찾았다")
