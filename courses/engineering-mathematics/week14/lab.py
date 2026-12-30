# 14주차 · 벡터 적분: 선적분과 적분 정리
import math

RADIUS = 1.0                         # 원 C 와 원판 D 의 반지름
EXACT = math.pi / 2 * RADIUS ** 4    # 손으로 구한 순환 (P, Q 를 바꾸면 함께 고친다)
NR, NT = 40, 40                      # 이중적분의 격자 (반지름 방향, 각 방향)
H = 1e-4

def P(x, y):                         # 그린 정리에 쓸 벡터장 F = (P, Q)
    return -x * x * y

def Q(x, y):
    return x * y * y

def circle(t):                       # 닫힌 경로 C: 반시계 방향 원, t 는 0 에서 1
    return RADIUS * math.cos(2 * math.pi * t), RADIUS * math.sin(2 * math.pi * t)

def path1(t):                        # (0, 0) 에서 (1, 2) 까지 직선
    return t, 2 * t

def path2(t):                        # 같은 두 점을 잇는 포물선
    return t, 2 * t * t

def line(Fx, Fy, path, n, flux=False):
    total = 0.0                      # 중점 규칙: Σ F(중점)·Δr, flux 면 Σ F·n Δs
    for k in range(n):
        (x0, y0), (x1, y1) = path(k / n), path((k + 1) / n)
        xm, ym = path((k + 0.5) / n)
        dx, dy = x1 - x0, y1 - y0
        total += Fx(xm, ym) * dy - Fy(xm, ym) * dx if flux else Fx(xm, ym) * dx + Fy(xm, ym) * dy
    return total

def double(g):                       # 원판 위의 이중적분 (극좌표 중점 규칙, dA = r dr dθ)
    dr, dt = RADIUS / NR, 2 * math.pi / NT
    return sum(g((i + 0.5) * dr * math.cos((j + 0.5) * dt), (i + 0.5) * dr * math.sin((j + 0.5) * dt))
               * (i + 0.5) * dr * dr * dt for i in range(NR) for j in range(NT))

rot = lambda x, y: (Q(x + H, y) - Q(x - H, y) - P(x, y + H) + P(x, y - H)) / (2 * H)   # ∂Q/∂x − ∂P/∂y
print("  n     ∮ P dx + Q dy    해석값과의 차")
for n in (4, 8, 16, 32, 64, 128):
    c = line(P, Q, circle, n)
    print(f"{n:4d}   {c:14.6f}   {abs(c - EXACT):10.2e}")
inside = double(rot)
print(f"그린 정리: 순환 {c:.6f} = 이중적분 {inside:.6f} (해석값 {EXACT:.6f})")
tol = 5e-3 * max(1.0, RADIUS ** 4)                       # 반지름이 커지면 값도 R⁴ 로 커진다
assert abs(c - inside) < tol and abs(c - EXACT) < tol

for name, Fx, Fy in (("보존장 (2xy, x²)", lambda x, y: 2 * x * y, lambda x, y: x * x),
                     ("비보존장 (−y, x)", lambda x, y: -y, lambda x, y: x)):
    w1, w2 = line(Fx, Fy, path1, 200), line(Fx, Fy, path2, 200)
    print(f"{name}: 직선 {w1:.4f}, 곡선 {w2:.4f}, 차 {abs(w1 - w2):.4f}")
assert abs(line(lambda x, y: 2 * x * y, lambda x, y: x * x, path2, 200) - 2) < 1e-3   # φ = x²y, φ(1,2) − φ(0,0) = 2

area = line(lambda x, y: -y, lambda x, y: x, circle, 128) / 2
flux = line(lambda x, y: x ** 3, lambda x, y: y ** 3, circle, 128, flux=True)
inside_div = double(lambda x, y: 3 * x * x + 3 * y * y)
print(f"넓이 = ½∮(x dy − y dx) = {area:.6f} (πR² = {math.pi * RADIUS ** 2:.6f})")
print(f"발산 정리(평면): 유출량 {flux:.6f} = ∬ ∇·F dA {inside_div:.6f}")
assert abs(area - math.pi * RADIUS ** 2) < tol and abs(flux - inside_div) < tol
print(f"PASS 그린 정리 양변 {c:.4f} = {inside:.4f}, 보존장은 경로 독립, 유출량 {flux:.4f}")
