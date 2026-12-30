# 9주차 · 급수해와 르장드르 다항식
import math
from fractions import Fraction as F

X = 2.0                 # cos x 의 부분합을 비교할 점
DEGREES = [2, 4, 8, 12, 16]
NMAX = 5                # P_0 … P_NMAX 를 만든다

def series_cos(x, degree):
    """y'' + y = 0, y(0) = 1, y'(0) = 0 의 급수해. 점화식 a(k+2) = -a(k) / ((k+2)(k+1))"""
    a, total = [1.0, 0.0], 0.0
    for k in range(degree + 1):
        if k >= 2:
            a.append(-a[k - 2] / (k * (k - 1)))
        total += a[k] * x ** k
    return total

def legendre_series(n):
    """르장드르 방정식의 점화식 a(k+2) = -(n-k)(n+k+1) / ((k+2)(k+1)) · a(k) 로 다항식 해를 만든다."""
    a = [F(0)] * (n + 1)
    a[n % 2] = F(1)                                  # n 이 짝수면 a0, 홀수면 a1 에서 출발
    for k in range(n % 2, n - 1, 2):
        a[k + 2] = F(-(n - k) * (n + k + 1), (k + 2) * (k + 1)) * a[k]
    scale = sum(a)                                   # P_n(1) = 1 이 되게 맞춘다
    return [c / scale for c in a]

def bonnet(nmax):
    """(n+1) P(n+1) = (2n+1) x P(n) - n P(n-1)"""
    P = [[F(1)], [F(0), F(1)]]
    for n in range(1, nmax):
        nxt = [F(0)] + [(2 * n + 1) * c for c in P[n]]
        for i, c in enumerate(P[n - 1]):
            nxt[i] -= n * c
        P.append([c / (n + 1) for c in nxt])
    return P

def integral(p, q):
    """∫ p(x) q(x) dx, -1 ≤ x ≤ 1 (다항식이므로 정확히 계산)"""
    prod = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            prod[i + j] += a * b
    return sum(2 * c / (k + 1) for k, c in enumerate(prod) if k % 2 == 0)

def residual(p, n, x):
    """(1 - x²) y'' - 2x y' + n(n+1) y 에 다항식 p 를 넣은 값"""
    d1 = [k * c for k, c in enumerate(p)][1:] or [F(0)]
    d2 = [k * c for k, c in enumerate(d1)][1:] or [F(0)]
    val = lambda q: sum(c * x ** k for k, c in enumerate(q))
    return (1 - x * x) * val(d2) - 2 * x * val(d1) + n * (n + 1) * val(p)

print(f"y'' + y = 0 의 급수해 부분합, x = {X} (참값 cos {X} = {math.cos(X):.6f})")
for d in DEGREES:
    s = series_cos(X, d)
    print(f"  {d:2d}차까지  {s:10.6f}   오차 {abs(s - math.cos(X)):.1e}")
assert abs(series_cos(X, DEGREES[-1]) - math.cos(X)) < 1e-6

P = bonnet(NMAX)
print("르장드르 다항식의 계수 (상수항부터)")
for n in range(NMAX + 1):
    assert legendre_series(n) == P[n]                # 급수해와 보네 점화식이 같은 다항식을 준다
    assert all(residual(P[n], n, F(x, 4)) == 0 for x in range(-4, 5))
    print(f"  P{n} = {[str(c) for c in P[n]]}")

print("직교성: ∫ P_m P_n dx")
for m in range(4):
    print("  " + "  ".join(f"{str(integral(P[m], P[n])):>4}" for n in range(4)))
assert all(integral(P[m], P[n]) == (F(2, 2 * n + 1) if m == n else 0) for m in range(NMAX + 1) for n in range(NMAX + 1))
print(f"PASS 급수해와 보네 점화식이 P0–P{NMAX} 에서 일치, ∫ P_n² dx = 2/(2n+1), P3(0.5) = {float(sum(c * F(1, 2) ** k for k, c in enumerate(P[3])))}")
