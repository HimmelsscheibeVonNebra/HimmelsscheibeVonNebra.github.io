# 2주차 · 1계 선형 방정식과 모델링
import math

R = 2000.0        # 저항 (Ω)
C = 0.001         # 축전기 (F)
E = 5.0           # 전원 전압 (V)
V0 = 0.0          # 축전기의 처음 전압 (V)
TAU = R * C       # 시정수 (s)

def source(t):    # 전원 전압 E(t). 상수가 아니어도 된다
    return E

def v_exact(t):   # 전원이 상수 E 일 때의 해
    return E + (V0 - E) * math.exp(-t / TAU)

def simpson(g, a, b, n=200):          # 심프슨 공식으로 구한 정적분
    h = (b - a) / n
    s = g(a) + g(b) + sum((4 if i % 2 else 2) * g(a + i * h) for i in range(1, n))
    return s * h / 3

def v_factor(t):  # 적분인자 e^(t/τ) 를 곱해 얻은 해의 공식을 수치 적분으로 계산
    integral = simpson(lambda s: math.exp(s / TAU) * source(s) / TAU, 0.0, t)
    return math.exp(-t / TAU) * (V0 + integral)

def deriv(g, t, h=1e-4):
    return (g(t + h) - g(t - h)) / (2 * h)

print(f"RC 회로: R = {R:g} Ω, C = {C:g} F, 시정수 τ = RC = {TAU:g} s, E = {E:g} V")
print("   t/τ    t(s)   v 공식   v 적분인자   진행률    잔차 τv'+v-E")
for k in range(6):
    t = k * TAU
    v, vf = v_exact(t), v_factor(t)
    res = TAU * deriv(v_exact, t) + v - source(t)      # 해를 방정식에 대입한 잔차
    print(f"  {k:>3}  {t:6.2f}  {v:7.4f}  {vf:9.4f}  {100 * (v - V0) / (E - V0):6.2f}%   {res:9.1e}")
    assert abs(v - vf) < 1e-6 and abs(res) < 1e-6
assert abs(v_exact(0) - V0) < 1e-12

t99 = -TAU * math.log(0.01)           # 전원 전압과의 차이가 처음의 1% 로 줄어드는 시간
print(f"t = τ 에서 v = {v_exact(TAU):.4f} V, 차이가 1% 로 줄어드는 시간 = {t99:.4f} s ({t99 / TAU:.3f}τ)")
assert abs((v_exact(t99) - E) - 0.01 * (V0 - E)) < 1e-9

# 적분인자의 둘째 예: y' + 2y = e^(-t), y(0) = 0 → y = e^(-t) - e^(-2t)
y = lambda t: math.exp(-t) - math.exp(-2 * t)
print("y' + 2y = e^(-t), y(0) = 0 의 해 y = e^(-t) - e^(-2t)")
for t in (0.0, 0.5, 1.0, 2.0):
    lhs = deriv(y, t) + 2 * y(t)
    print(f"  t={t:3.1f}  y={y(t):.4f}  y'+2y={lhs:.6f}  e^(-t)={math.exp(-t):.6f}")
    assert abs(lhs - math.exp(-t)) < 1e-6
t_peak = math.log(2)
assert abs(deriv(y, t_peak)) < 1e-8 and abs(y(t_peak) - 0.25) < 1e-12

# 완전 방정식 (2xy + 3)dx + (x² + 4y)dy = 0 의 판정과 퍼텐셜 F = x²y + 3x + 2y²
M = lambda x, y: 2 * x * y + 3
N = lambda x, y: x * x + 4 * y
F = lambda x, y: x * x * y + 3 * x + 2 * y * y
x0, y0, h = 1.0, 2.0, 1e-5
My = (M(x0, y0 + h) - M(x0, y0 - h)) / (2 * h)
Nx = (N(x0 + h, y0) - N(x0 - h, y0)) / (2 * h)
Fx = (F(x0 + h, y0) - F(x0 - h, y0)) / (2 * h)
Fy = (F(x0, y0 + h) - F(x0, y0 - h)) / (2 * h)
print(f"완전성 판정 (1, 2): ∂M/∂y = {My:.4f}, ∂N/∂x = {Nx:.4f}, F(1, 2) = {F(x0, y0):g}")
assert abs(My - Nx) < 1e-6 and abs(Fx - M(x0, y0)) < 1e-6 and abs(Fy - N(x0, y0)) < 1e-6

# 뉴턴 냉각 T' = -k(T - Ta): 90 도가 10 분 뒤 60 도, 주변 20 도
Ta, T_start, T_10 = 20.0, 90.0, 60.0
k = math.log((T_start - Ta) / (T_10 - Ta)) / 10
t40 = math.log((T_start - Ta) / (40.0 - Ta)) / k
print(f"뉴턴 냉각: k = {k:.5f} /분, 시정수 1/k = {1 / k:.2f} 분, 40 도가 되는 시간 = {t40:.2f} 분")
assert abs(Ta + (T_start - Ta) * math.exp(-k * t40) - 40.0) < 1e-9
print(f"PASS 시정수 {TAU:g} s, v(τ) = {v_exact(TAU):.4f} V, 공식·적분인자·대입 검사 일치")
