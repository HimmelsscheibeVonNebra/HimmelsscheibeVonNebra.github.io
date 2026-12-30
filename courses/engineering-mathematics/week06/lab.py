# 6주차 · 라플라스 변환
import math

S = 2.0                                     # 변환을 계산해 볼 s 값
B, C = 3.0, 2.0                             # y″ + B y′ + C y = F (상수 입력)
F = 4.0
Y0, V0 = 0.0, 0.0                           # y(0), y′(0)
T_END, N = 40.0, 4000                       # 수치 적분의 상한과 구간 수(짝수)

def laplace(f, s):                          # ∫0^T f(t) e^(-st) dt, 심프슨 공식
    h = T_END / N
    g = lambda t: f(t) * math.exp(-s * t)
    return h / 3 * (g(0) + g(T_END) + sum((4 if k % 2 else 2) * g(k * h) for k in range(1, N)))

TABLE = [                                   # (f 이름, f, F 이름, F)
    ("1", lambda t: 1.0, "1/s", lambda s: 1 / s),
    ("t", lambda t: t, "1/s^2", lambda s: 1 / s ** 2),
    ("e^(-2t)", lambda t: math.exp(-2 * t), "1/(s+2)", lambda s: 1 / (s + 2)),
    ("sin 3t", lambda t: math.sin(3 * t), "3/(s^2+9)", lambda s: 3 / (s * s + 9)),
    ("cos 3t", lambda t: math.cos(3 * t), "s/(s^2+9)", lambda s: s / (s * s + 9)),
]
print(f"기본 변환표를 s = {S} 에서 확인")
print("f(t)       F(s)         수치 적분     공식")
for fname, f, Fname, Fs in TABLE:
    num = laplace(f, S)
    print(f"{fname:<10} {Fname:<11} {num:9.6f} {Fs(S):9.6f}")
    assert abs(num - Fs(S)) < 1e-6

f, df = TABLE[3][1], lambda t: 3 * math.cos(3 * t)      # 미분 규칙 L{f′} = sF − f(0)
print(f"미분 규칙: L{{(sin 3t)′}} = {laplace(df, S):.6f}, sF − f(0) = {S * TABLE[3][3](S) - f(0):.6f}")
assert abs(laplace(df, S) - (S * TABLE[3][3](S) - f(0))) < 1e-6

# 초깃값 문제: (s² + Bs + C)Y − (s + B)·Y0 − V0 = F/s  →  Y = P(s) / (s (s − p1)(s − p2))
disc = B * B - 4 * C
assert disc > 0, "특성근이 서로 다른 실근일 때만 다룬다"
poles = [0.0, (-B + math.sqrt(disc)) / 2, (-B - math.sqrt(disc)) / 2]
P = lambda s: Y0 * s * s + (V0 + B * Y0) * s + F
Ys = lambda s: P(s) / (s * (s - poles[1]) * (s - poles[2]))
coef = [P(p) / math.prod(p - q for q in poles if q != p) for p in poles]   # 가리기 방법
print(f"\ny″ + {B:g}y′ + {C:g}y = {F:g}, y(0) = {Y0:g}, y′(0) = {V0:g}")
for p, a in zip(poles, coef):
    print(f"  극점 s = {p:5.2f}  계수 {a:8.4f}  →  항 {a:.4f}·e^({p:g}t)")
y = lambda t: sum(a * math.exp(p * t) for p, a in zip(poles, coef))

print("   t      y(t)    y″ + By′ + Cy")
h = 1e-3
for t in [0.0, 0.5, 1.0, 2.0, 4.0]:
    d1 = (y(t + h) - y(t - h)) / (2 * h)
    d2 = (y(t + h) - 2 * y(t) + y(t - h)) / h ** 2
    lhs = d2 + B * d1 + C * y(t)
    print(f"{t:4.1f} {y(t):9.5f} {lhs:12.5f}")
    assert abs(lhs - F) < 1e-4              # 방정식을 만족하는가
d0 = (y(h) - y(-h)) / (2 * h)
assert abs(y(0) - Y0) < 1e-9 and abs(d0 - V0) < 1e-5    # 초기 조건
print(f"검산: y 의 변환 {laplace(y, S):.6f}, Y({S:g}) = {Ys(S):.6f}, 최종값 y(∞) = {coef[0]:g}")
assert abs(laplace(y, S) - Ys(S)) < 1e-6
print("PASS 변환표 5개와 미분 규칙을 수치 적분으로 확인, 부분분수 해가 방정식과 초기 조건을 만족")
