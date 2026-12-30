# 14주차 · 편미분방정식 2: 파동 방정식과 라플라스 방정식
import math

L, C = 1.0, 1.0                  # 현의 길이, 파동 속도 c (u_tt = c²·u_xx)
NX = 10                          # 현의 구간 수 (dx = L/NX)
COURANT = 1.0                    # 쿠랑 수 c·dt/dx. 1 이하여야 안정하다
T_END = 2.0                      # 계산할 시간 (주기는 2L/c)
NG = 4                           # 판의 한 변을 나눈 칸 수 (내부 격자점은 (NG−1)² 개)
TOP = 100.0                      # 판 윗변의 온도. 나머지 세 변은 0
TOL = 1e-6                       # 반복을 멈추는 변화량

def f(x):                        # 현의 초기 모양: 가운데를 0.1 만큼 들어 올린 삼각형
    return 0.2 * min(x, L - x)

def odd_ext(x):                  # f 를 홀함수, 주기 2L 로 확장한다
    x = (x + L) % (2 * L) - L
    return f(x) if x >= 0 else -f(-x)

def dalembert(x, t):             # u = [f(x − ct) + f(x + ct)] / 2
    return (odd_ext(x - C * t) + odd_ext(x + C * t)) / 2

# 1) 파동 방정식: 양 끝이 고정된 현, 초기 속도 0
dx = L / NX
dt = COURANT * dx / C
s2 = COURANT ** 2
steps = round(T_END / dt)
prev = [f(i * dx) for i in range(NX + 1)]
cur = [0.0] + [prev[i] + s2 / 2 * (prev[i + 1] - 2 * prev[i] + prev[i - 1]) for i in range(1, NX)] + [0.0]
mid, worst = NX // 2, 0.0
print(f"dx = {dx}, dt = {dt:.3f}, 쿠랑 수 = {COURANT}, {steps}걸음, 주기 = {2 * L / C}")
print("    t    유한차분 u(L/2)  달랑베르 u(L/2)")
for n in range(1, steps + 1):
    if n > 1:
        nxt = [0.0] + [2 * cur[i] - prev[i] + s2 * (cur[i + 1] - 2 * cur[i] + cur[i - 1]) for i in range(1, NX)] + [0.0]
        prev, cur = cur, nxt
    worst = max(worst, max(abs(cur[i] - dalembert(i * dx, n * dt)) for i in range(NX + 1)))
    if n % (steps // 8) == 0:
        print(f"{n * dt:6.2f}   {cur[mid]:12.5f}   {dalembert(mid * dx, n * dt):12.5f}")
print(f"달랑베르 해와의 최대 차이 = {worst:.2e}")
assert worst < 0.02 and max(abs(v) for v in cur) < 1.0       # 불안정하면 값이 폭발한다

# 2) 라플라스 방정식: 정사각형 판의 정상 상태 온도 (가우스–자이델 반복)
g = [[TOP if i == 0 else 0.0 for j in range(NG + 1)] for i in range(NG + 1)]
for sweep in range(1, 1000):
    change = 0.0
    for i in range(1, NG):
        for j in range(1, NG):
            new = (g[i - 1][j] + g[i + 1][j] + g[i][j - 1] + g[i][j + 1]) / 4     # 이웃 네 점의 평균
            change = max(change, abs(new - g[i][j]))
            g[i][j] = new
    if change < TOL:
        break
print(f"{NG}×{NG} 칸 격자, 반복 {sweep}회 (마지막 변화량 {change:.1e})")
for i in range(NG + 1):
    print("  " + " ".join(f"{v:7.3f}" for v in g[i]))
center = g[NG // 2][NG // 2]
inner = [g[i][j] for i in range(1, NG) for j in range(1, NG)]
assert sweep < 999 and 0.0 < min(inner) and max(inner) < TOP  # 최대 원리: 최댓값과 최솟값은 경계에 있다
assert NG % 2 or abs(center - TOP / 4) < 1e-4                # NG 가 짝수면 정중앙은 윗변 온도의 1/4
if (COURANT, T_END, NX) == (1.0, 2.0, 10):
    assert worst < 1e-12 and abs(cur[mid] - 0.1) < 1e-12     # 쿠랑 수 1 이면 격자점에서 정확하다
print(f"PASS 현은 한 주기 뒤 u(L/2) = {cur[mid]:.4f}, 달랑베르와 차이 {worst:.0e}, 판의 ({NG // 2}, {NG // 2}) 점 {center:.3f}")
