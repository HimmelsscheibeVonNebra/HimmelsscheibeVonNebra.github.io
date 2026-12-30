# 4주차 · 비제차 방정식과 강제 진동
import math

M = 1.0           # 질량 (kg)
C = 0.5           # 감쇠 계수 (N·s/m), 0 보다 커야 한다
K = 4.0           # 스프링 상수 (N/m)
F0 = 1.0          # 구동력의 진폭 (N)
OMEGA = 2.0       # 구동 각진동수 (rad/s)
DT = 0.01         # 룽게–쿠타 걸음 크기

def coeffs(w):    # 미정계수법: yp = a·cos wt + b·sin wt 의 계수
    d = (K - M * w * w) ** 2 + (C * w) ** 2
    return F0 * (K - M * w * w) / d, F0 * C * w / d

def amplitude(w): # 정상 상태 진폭 √(a² + b²)
    return F0 / math.sqrt((K - M * w * w) ** 2 + (C * w) ** 2)

def simulate(w, t_end):               # y(0) = y'(0) = 0 에서 4차 룽게–쿠타로 적분
    acc = lambda t, y, v: (F0 * math.cos(w * t) - C * v - K * y) / M
    t, y, v, out = 0.0, 0.0, 0.0, []
    while t < t_end:
        k1y, k1v = v, acc(t, y, v)
        k2y, k2v = v + DT / 2 * k1v, acc(t + DT / 2, y + DT / 2 * k1y, v + DT / 2 * k1v)
        k3y, k3v = v + DT / 2 * k2v, acc(t + DT / 2, y + DT / 2 * k2y, v + DT / 2 * k2v)
        k4y, k4v = v + DT * k3v, acc(t + DT, y + DT * k3y, v + DT * k3v)
        y += DT / 6 * (k1y + 2 * k2y + 2 * k3y + k4y)
        v += DT / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        t += DT
        out.append((t, y))
    return out

w0 = math.sqrt(K / M)
a, b = coeffs(OMEGA)
yp = lambda t: a * math.cos(OMEGA * t) + b * math.sin(OMEGA * t)
print(f"M = {M:g}, C = {C:g}, K = {K:g}, F0 = {F0:g}, ω₀ = {w0:g}")
print(f"ω = {OMEGA:g}: yp = {a:.4f}·cos {OMEGA:g}t + {b:.4f}·sin {OMEGA:g}t, "
      f"진폭 {amplitude(OMEGA):.4f}, 위상 지연 {math.degrees(math.atan2(b, a)):.2f}도")
h = 1e-3
def lhs(y, t, m, c, k):               # m·y'' + c·y' + k·y 를 중심차분으로 계산
    return m * (y(t + h) - 2 * y(t) + y(t - h)) / h ** 2 + c * (y(t + h) - y(t - h)) / (2 * h) + k * y(t)
for t in (0.0, 0.7, 1.9, 3.3):        # 특수해를 방정식에 대입
    assert abs(lhs(yp, t, M, C, K) - F0 * math.cos(OMEGA * t)) < 1e-5
    assert abs(lhs(math.exp, t, 1, 3, 2) - 6 * math.exp(t)) < 1e-3                       # y''+3y'+2y = 6e^t
    assert abs(lhs(lambda s: s / 4 * math.sin(2 * s), t, 1, 0, 4) - math.cos(2 * t)) < 1e-5   # y''+4y = cos 2t
print("미정계수법의 특수해 세 개(yp, e^t, (t/4)·sin 2t)가 각 방정식을 만족")

settle = 12 * 2 * M / C               # 과도 응답 e^(-Ct/2M) 이 e^(-12) 로 줄어드는 시간
path = simulate(OMEGA, settle + 2 * math.pi / OMEGA)
measured = max(abs(y) for t, y in path if t >= settle)
print(f"수치 적분: t ≥ {settle:g} 의 한 주기에서 잰 진폭 {measured:.4f} (공식 {amplitude(OMEGA):.4f})")
assert abs(measured - amplitude(OMEGA)) < 1e-3

print("    ω    진폭 A(ω)")
for i in range(1, 15):
    w = 0.25 * i
    print(f"  {w:4.2f}  {amplitude(w):7.4f}  " + "#" * round(40 * amplitude(w) * C * w0 / F0))
peak_w = max((0.001 * i for i in range(1, 4001)), key=amplitude)     # 촘촘히 훑어 찾은 봉우리
if C * C < 2 * M * K:
    w_r = math.sqrt(K / M - C * C / (2 * M * M))                     # 공진 각진동수의 공식
    print(f"공진 봉우리: 탐색 ω = {peak_w:.3f}, 공식 ω_r = {w_r:.4f}, 최대 진폭 {amplitude(w_r):.4f}, 정적 변위 F0/K = {F0 / K:g}")
    assert abs(peak_w - w_r) < 1e-3
    assert abs(amplitude(w_r) - F0 / (C * math.sqrt(K / M - C * C / (4 * M * M)))) < 1e-12
else:
    print(f"봉우리 없음 (C² ≥ 2MK): 진폭은 ω 가 0 에 가까울 때 가장 크고 F0/K = {F0 / K:g} 를 넘지 않는다")
    assert peak_w == 0.001
print(f"PASS ω = {OMEGA:g} 의 정상 상태 진폭 {amplitude(OMEGA):.4f} 을 대입과 수치 적분으로 확인, 진폭 최대는 ω = {peak_w:.3f}")
