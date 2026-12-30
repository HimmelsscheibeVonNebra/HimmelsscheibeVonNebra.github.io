# 1주차 · 1계 상미분방정식과 변수분리
import math

K = -0.5          # y' = K·y 의 비례 상수 (음수면 감쇠, 양수면 성장)
Y0 = 4.0          # 초깃값 y(0)
H = 1e-4          # 수치 미분의 간격

def f(t, y):      # 방정식의 우변 y' = f(t, y)
    return K * y

def sol(t):       # 변수분리로 구한 해
    return Y0 * math.exp(K * t)

def deriv(g, t, h=H):                 # 중심차분으로 구한 도함수
    return (g(t + h) - g(t - h)) / (2 * h)

def mark(s):                          # 기울기를 문자 하나로 바꾼다
    if abs(s) < 0.25:
        return "-"
    if abs(s) > 1.5:
        return "|"
    return "/" if s > 0 else "\\"

print(f"방향장: y' = {K}·y  (가로 t = 0 … 4, 세로 y = 4 … -4)")
for y in range(4, -5, -1):
    row = " ".join(mark(f(0.5 * i, y)) for i in range(9))
    print(f"  y={y:>2} | {row}")
assert mark(f(0, 0)) == "-"           # y = 0 은 평형해라 기울기가 0 이다

print(f"해 y = {Y0}·e^({K}t) 를 방정식에 대입")
print("    t      y(t)   수치미분 y'   f(t, y)      차이")
for i in range(6):
    t = 0.8 * i
    dy, rhs = deriv(sol, t), f(t, sol(t))
    print(f"  {t:3.1f}  {sol(t):8.4f}  {dy:10.6f}  {rhs:9.6f}  {abs(dy - rhs):.1e}")
    assert abs(dy - rhs) < 1e-6
assert abs(sol(0) - Y0) < 1e-12       # 초기 조건

t_half = math.log(2) / abs(K)         # 값이 절반(또는 두 배)이 되는 시간
ratio = sol(t_half) / Y0
print(f"ln 2 / |K| = {t_half:.4f} 에서 y = {sol(t_half):.4f} (초깃값의 {ratio:.2f}배)")
assert abs(ratio - (0.5 if K < 0 else 2.0)) < 1e-12

# 둘째 예: y' = t·y², y(0) = 1 → 변수분리하면 y = 1 / (1 - t²/2)
g = lambda t, y: t * y * y
gsol = lambda t: 1 / (1 - t * t / 2)
print("둘째 예 y' = t·y², y(0) = 1, 해 y = 1/(1 - t²/2)")
for t in (0.0, 0.5, 1.0, 1.2, 1.4):
    dy, rhs = deriv(gsol, t, 1e-5), g(t, gsol(t))
    print(f"  t={t:3.1f}  y={gsol(t):9.4f}  수치미분 {dy:11.4f}  우변 {rhs:11.4f}")
    assert abs(dy - rhs) < 1e-4 * max(1.0, abs(rhs))
assert abs(gsol(1.0) - 2.0) < 1e-12
print(f"  t = √2 = {math.sqrt(2):.4f} 에서 분모가 0 이 되어 해가 발산한다")
print(f"PASS y' = {K}y 의 해 {Y0}e^({K}t) 와 y' = t·y² 의 해가 방정식을 만족, ln 2/|K| = {t_half:.4f}")
