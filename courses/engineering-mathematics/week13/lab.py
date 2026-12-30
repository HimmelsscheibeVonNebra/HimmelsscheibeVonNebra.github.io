# 13주차 · 편미분방정식 1: 열 방정식
import math

L = 1.0                          # 막대의 길이
K = 1.0                          # 열확산 계수 k (u_t = k·u_xx)
NX = 10                          # 공간 구간 수 (dx = L/NX)
R = 0.25                         # r = k·dt/dx². 0.5 이하여야 안정하다
T_END = 0.1                      # 비교할 시각
N_MODES = 9                      # 급수 해에 쓸 모드 수
M = 200                          # 계수 적분의 구간 수

def f(x):                        # 초기 온도 분포 u(x, 0). 양 끝은 0 도로 고정한다
    return 100.0

def b(n):                        # 사인 급수 계수 b_n = (2/L) ∫ f(x) sin(nπx/L) dx (중점 공식)
    h = L / M
    return 2 / L * h * sum(f((i + 0.5) * h) * math.sin(n * math.pi * (i + 0.5) * h / L) for i in range(M))

def rate(n):                     # n번 모드의 감쇠율 k(nπ/L)²
    return K * (n * math.pi / L) ** 2

B = [b(n) for n in range(1, N_MODES + 1)]

def series(x, t):                # u(x, t) = Σ b_n sin(nπx/L) e^(−k(nπ/L)² t)
    return sum(B[n - 1] * math.sin(n * math.pi * x / L) * math.exp(-rate(n) * t) for n in range(1, N_MODES + 1))

print(" n      b_n      감쇠율    e^(−감쇠율·T)")
for n in range(1, 6):
    print(f"{n:2d}  {B[n - 1]:9.4f}  {rate(n):8.3f}   {math.exp(-rate(n) * T_END):.2e}")

dx = L / NX
dt = R * dx * dx / K
steps = round(T_END / dt)
u = [0.0] + [f(i * dx) for i in range(1, NX)] + [0.0]       # 경계 조건 u(0, t) = u(L, t) = 0
mid = NX // 2
print(f"dx = {dx}, dt = {dt:.5f}, r = {R}, {steps}걸음")
print("    t     유한차분 u(L/2)   급수 u(L/2)")
for s in range(1, steps + 1):
    u = [0.0] + [u[i] + R * (u[i + 1] - 2 * u[i] + u[i - 1]) for i in range(1, NX)] + [0.0]
    if s % (steps // 4) == 0:
        print(f"{s * dt:6.3f}   {u[mid]:12.4f}   {series(mid * dx, s * dt):12.4f}")

print("    x     유한차분     급수       차이")
worst = 0.0
for i in range(NX // 2 + 1):
    exact = series(i * dx, steps * dt)
    worst = max(worst, abs(u[i] - exact))
    print(f"{i * dx:5.2f}   {u[i]:9.4f}  {exact:9.4f}  {u[i] - exact:8.4f}")

first = B[0] * math.exp(-rate(1) * T_END)                    # 첫 모드만으로 본 중앙 온도
print(f"첫 모드만: {first:.4f}, 급수 전체: {series(L / 2, T_END):.4f}, 최대 차이 {worst:.4f}")
assert all(abs(u[i] - u[NX - i]) < 1e-9 for i in range(NX))   # 좌우 대칭
assert max(u) <= 100.0 and min(u) >= 0.0                     # 최대 원리: 처음 범위를 벗어나지 않는다
assert worst < 1.0                                           # 급수 해와 유한차분이 1 도 안에서 일치
if (L, K, T_END) == (1.0, 1.0, 0.1) and f(0.3) == f(0.6) == 100.0:
    assert abs(B[0] - 400 / math.pi) < 0.01 and abs(B[1]) < 1e-9
    assert abs(series(0.5, 0.1) - 47.4491) < 1e-3
print(f"PASS 중앙 온도 급수 {series(L / 2, T_END):.2f}, 유한차분 {u[mid]:.2f}, 최대 차이 {worst:.2f}")
