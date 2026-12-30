# 11주차 · 푸리에 급수
import math

PI = math.pi
M = 200                          # 수치 적분의 구간 수 (중점 공식)
N_COEF = 7                       # 계수를 구할 최고 차수
HARMONICS = [1, 3, 9, 19, 39]    # 부분합에 넣을 최고 차수

def square(x):                   # 주기 2π 인 사각파: (0, π) 에서 1, (−π, 0) 에서 −1
    return 1.0 if math.sin(x) >= 0 else -1.0

def exact_b(n):                  # 손으로 구한 사인 계수
    return 4 / (n * PI) if n % 2 else 0.0

F, EXACT_B = square, exact_b

def integrate(g, a=-PI, b=PI, m=M):
    h = (b - a) / m
    return h * sum(g(a + (i + 0.5) * h) for i in range(m))

def coef(f, n):                  # a_n, b_n 을 정의대로 적분한다
    a = integrate(lambda x: f(x) * math.cos(n * x)) / PI
    b = integrate(lambda x: f(x) * math.sin(n * x)) / PI
    return a, b

print("직교성: ∫ sin x·sin 2x dx = %.6f, ∫ sin 2x·sin 2x dx = %.6f"
      % (abs(integrate(lambda x: math.sin(x) * math.sin(2 * x))), integrate(lambda x: math.sin(2 * x) ** 2)))
assert abs(integrate(lambda x: math.sin(x) * math.sin(2 * x))) < 1e-9
assert abs(integrate(lambda x: math.sin(2 * x) ** 2) - PI) < 1e-9

print(" n    |a_n|       b_n    손계산 b_n")
B = {}
for n in range(1, N_COEF + 1):
    a, b = coef(F, n)
    B[n] = b
    print(f"{n:2d}  {abs(a):8.5f}  {round(b, 5) + 0.0:8.5f}  {EXACT_B(n):8.5f}")
    assert abs(a) < 1e-9 and abs(b - EXACT_B(n)) < 1e-3      # 홀함수이므로 a_n = 0

def partial(x, top):             # 손계산 계수로 만든 부분합 S_top(x)
    return sum(EXACT_B(n) * math.sin(n * x) for n in range(1, top + 1))

print("최고 차수   S(π/2)    봉우리 위치   봉우리 값   오버슈트")
peaks = []
for top in HARMONICS:
    step = PI / (top + 1) / 8                                # 첫 봉우리 근처만 촘촘히 훑는다
    best = max((partial(k * step, top), k * step) for k in range(1, 17))
    peaks.append(best[0])
    print(f"{top:6d}    {partial(PI / 2, top):8.5f}   {best[1]:8.5f}    {best[0]:8.5f}   {best[0] - 1:8.5f}")

energy = sum(b * b for b in B.values())                      # 파세발: (1/π)∫f² = Σ b_n²
total = integrate(lambda x: F(x) ** 2) / PI
print(f"파세발: (1/π)∫f² = {total:.5f}, n ≤ {N_COEF} 까지 Σ b_n² = {energy:.5f} ({100 * energy / total:.1f}%)")

GIBBS = 1.17898                                              # (2/π)·Si(π)
assert energy < total                                        # 부분합의 에너지는 전체를 넘지 못한다
if F is square:                                              # 아래 검사는 사각파에만 해당한다
    assert abs(B[1] - 4 / PI) < 1e-3 and abs(B[2]) < 1e-9
    assert all(p > 1.17 for p in peaks) and abs(peaks[-1] - GIBBS) < 1e-3
    print(f"깁스 현상: 봉우리 {peaks[-1]:.4f} 는 항을 늘려도 1 이 아니라 {GIBBS} 로 간다")
print(f"PASS b_1 = {B[1]:.4f}, n ≤ {N_COEF} 의 Σ b_n² 은 전체의 {100 * energy / total:.1f}%")
