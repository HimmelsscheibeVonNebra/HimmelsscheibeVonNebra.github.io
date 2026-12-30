# 8주차 · 미분방정식의 수치해법
import math

E, TAU = 5.0, 0.5                           # RC 회로: v′ = (E − v)/τ, v(0) = 0
T_END = 1.0                                 # 오차를 재는 시각
STEPS = [0.2, 0.1, 0.05, 0.025]             # 걸음 크기 h (절반씩 줄인다)
H_TRACE = 0.2                               # 한 걸음씩 추적할 h
H_UNSTABLE = 1.25                           # 오일러법이 발산하는 h (2τ 보다 크다)

f = lambda t, v: (E - v) / TAU
exact = lambda t: E * (1 - math.exp(-t / TAU))

def euler(t, y, h):
    return y + h * f(t, y)

def heun(t, y, h):                          # 개선된 오일러법: 양 끝 기울기의 평균
    k1 = f(t, y)
    k2 = f(t + h, y + h * k1)
    return y + h * (k1 + k2) / 2

def rk4(t, y, h):                           # 4차 룽게–쿠타법
    k1 = f(t, y)
    k2 = f(t + h / 2, y + h / 2 * k1)
    k3 = f(t + h / 2, y + h / 2 * k2)
    k4 = f(t + h, y + h * k3)
    return y + h * (k1 + 2 * k2 + 2 * k3 + k4) / 6

METHODS = [("오일러", euler), ("개선 오일러", heun), ("RK4", rk4)]

def solve(method, h, t_end):
    y = 0.0
    for n in range(round(t_end / h)):
        y = method(n * h, y, h)
    return y

print(f"h = {H_TRACE} 로 한 걸음씩 (정확한 해 v = {E:g}(1 − e^(−t/{TAU:g})))")
print("   t     오일러   개선 오일러      RK4      정확한 해")
ys = [0.0, 0.0, 0.0]
for n in range(round(T_END / H_TRACE) + 1):
    t = n * H_TRACE
    print(f"{t:4.1f} {ys[0]:9.5f} {ys[1]:10.5f} {ys[2]:11.5f} {exact(t):11.5f}")
    ys = [m(t, y, H_TRACE) for (_, m), y in zip(METHODS, ys)]

print(f"\nt = {T_END:g} 에서의 전역 오차와 차수 (h 를 반으로 줄일 때 오차 비의 log2)")
print("     h      오일러   차수   개선 오일러  차수        RK4   차수")
prev, orders = None, []
for h in STEPS:
    errs = [abs(solve(m, h, T_END) - exact(T_END)) for _, m in METHODS]
    orders = [math.log2(p / e) for p, e in zip(prev, errs)] if prev else []
    cells = [f"{e:10.3e} {o:5.2f}" if prev else f"{e:10.3e}     -" for e, o in zip(errs, orders or errs)]
    print(f"{h:6.3f} " + "  ".join(cells))
    prev = errs
assert abs(orders[0] - 1) < 0.2 and abs(orders[1] - 2) < 0.2 and abs(orders[2] - 4) < 0.2

print(f"\n안정성: 오일러법은 한 걸음마다 오차에 (1 − h/τ) 를 곱한다. h < 2τ = {2 * TAU:g} 이어야 한다")
for h in (0.75, H_UNSTABLE):
    y, seq = 0.0, []
    for n in range(6):
        y = euler(n * h, y, h)
        seq.append(f"{y:.3f}")
    print(f"  h = {h:<5} 배율 {1 - h / TAU:+.2f}: " + ", ".join(seq))
assert abs(1 - H_UNSTABLE / TAU) > 1 and abs(y - E) > E     # 발산
print("PASS 오차의 차수 오일러 1, 개선 오일러 2, RK4 4 를 확인, 오일러법은 h > 2τ 에서 발산")
