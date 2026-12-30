# 10주차 · 프로베니우스 방법과 베셀 함수
import math

TERMS = 40              # 급수의 항 수
XS = [0, 1, 2, 3, 5, 8, 10]
ORDER = 1               # 점화식과 방정식을 검사할 차수 ν

def J(nu, x, terms=TERMS):
    """프로베니우스 급수 J_ν(x) = Σ (-1)^m / (m! Γ(m+ν+1)) · (x/2)^(2m+ν)"""
    return sum((-1) ** m / (math.factorial(m) * math.gamma(m + nu + 1)) * (x / 2) ** (2 * m + nu)
               for m in range(terms))

def J_integral(n, x, steps=200):
    """적분 표현 J_n(x) = (1/π) ∫ cos(nτ - x sin τ) dτ, 0 ≤ τ ≤ π (중점 공식)"""
    h = math.pi / steps
    return sum(math.cos(n * (i + 0.5) * h - x * math.sin((i + 0.5) * h)) for i in range(steps)) * h / math.pi

def zero(f, a, b):
    """부호가 바뀌는 구간 [a, b] 에서 이분법으로 근을 찾는다."""
    for _ in range(50):
        mid = (a + b) / 2
        a, b = (mid, b) if f(a) * f(mid) > 0 else (a, mid)
    return (a + b) / 2

def residual(nu, x, h=1e-3):
    """x² y'' + x y' + (x² - ν²) y 에 y = J_ν 를 넣은 값 (중심차분)"""
    y0, yp, ym = J(nu, x), J(nu, x + h), J(nu, x - h)
    return x * x * (yp - 2 * y0 + ym) / h ** 2 + x * (yp - ym) / (2 * h) + (x * x - nu * nu) * y0

print("    x      J0(x)      J1(x)      J2(x)   적분 표현 J0")
for x in XS:
    print(f"  {x:3d}  {J(0, x):9.5f}  {J(1, x):9.5f}  {J(2, x):9.5f}  {J_integral(0, x):9.5f}")
    assert abs(J(0, x) - J_integral(0, x)) < 1e-9 and abs(J(1, x) - J_integral(1, x)) < 1e-9

zeros = [zero(lambda t: J(0, t), a, a + 1) for a in range(10) if J(0, a) * J(0, a + 1) < 0]
print("J0 의 영점:", ", ".join(f"{z:.4f}" for z in zeros))
print("영점 사이의 간격:", ", ".join(f"{b - a:.4f}" for a, b in zip(zeros, zeros[1:])), f"(π = {math.pi:.4f})")
assert abs(zeros[0] - 2.4048) < 1e-4 and len(zeros) == 3

x, nu = 3.0, ORDER
left = J(nu - 1, x) + J(nu + 1, x)
print(f"점화식 x = {x}: J{nu - 1} + J{nu + 1} = {left:.6f}, (2ν/x) J{nu} = {2 * nu / x * J(nu, x):.6f}")
assert abs(left - 2 * nu / x * J(nu, x)) < 1e-12
slope = (J(0, x + 1e-5) - J(0, x - 1e-5)) / 2e-5
print(f"J0'({x}) = {slope:.6f}, -J1({x}) = {-J(1, x):.6f}")
assert abs(slope + J(1, x)) < 1e-8
print(f"베셀 방정식의 잔차 (ν = {nu}): " + ", ".join(f"x={t}: {residual(nu, t):.1e}" for t in (1.0, 3.0, 8.0)))
assert all(abs(residual(nu, t)) < 1e-4 for t in (1.0, 3.0, 8.0))
approx = math.sqrt(2 / (math.pi * 10)) * math.cos(10 - math.pi / 4)
print(f"큰 x 근사 √(2/πx) cos(x - π/4), x = 10: {approx:.5f} (J0(10) = {J(0, 10):.5f})")
print(f"PASS J0 의 영점 {zeros[0]:.4f}, {zeros[1]:.4f}, {zeros[2]:.4f}, 점화식과 J0' = -J1, 베셀 방정식을 수치로 확인")
