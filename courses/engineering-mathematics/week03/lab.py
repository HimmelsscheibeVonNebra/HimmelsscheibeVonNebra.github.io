# 3주차 · 2계 선형 제차 방정식
import cmath, math

M = 1.0           # 질량 (kg)
K = 4.0           # 스프링 상수 (N/m)
C_LIST = [5.0, 4.0, 2.0, 0.0]         # 비교할 감쇠 계수 (N·s/m)
Y0, V0 = 1.0, 0.0                     # 초기 변위 y(0), 초기 속도 y'(0)

def roots(c):     # 특성방정식 M·r² + c·r + K = 0 의 두 근
    d = cmath.sqrt(c * c - 4 * M * K)
    return (-c + d) / (2 * M), (-c - d) / (2 * M)

def classify(c):
    disc = c * c - 4 * M * K
    if c == 0:
        return "비감쇠"
    return "과감쇠" if disc > 0 else "임계감쇠" if disc == 0 else "부족감쇠"

def solution(c):  # 초기 조건을 만족하는 해 y(t) 를 함수로 돌려준다
    r1, r2 = roots(c)
    if c * c == 4 * M * K:            # 중근: y = (C1 + C2·t)e^(rt)
        r = r1.real
        return lambda t: (Y0 + (V0 - r * Y0) * t) * math.exp(r * t)
    c1 = (V0 - r2 * Y0) / (r1 - r2)   # y = C1·e^(r1 t) + C2·e^(r2 t), 복소근이면 켤레가 되어 실수
    c2 = Y0 - c1
    return lambda t: (c1 * cmath.exp(r1 * t) + c2 * cmath.exp(r2 * t)).real

def residual(c, y, t, h=1e-3):        # M·y'' + c·y' + K·y 를 중심차분으로 계산
    d1 = (y(t + h) - y(t - h)) / (2 * h)
    d2 = (y(t + h) - 2 * y(t) + y(t - h)) / (h * h)
    return M * d2 + c * d1 + K * y(t)

fmt = lambda z: f"{z.real + 0.0:.4f}" if abs(z.imag) < 1e-12 else f"{z.real + 0.0:.4f}{z.imag:+.4f}i"
w0 = math.sqrt(K / M)
print(f"M = {M:g}, K = {K:g}, 고유 각진동수 ω₀ = √(K/M) = {w0:g}, 임계 감쇠 계수 2√(MK) = {2 * math.sqrt(M * K):g}")
print("    c  감쇠비 ζ  분류       특성근 r1, r2")
sols = {}
for c in C_LIST:
    r1, r2 = roots(c)
    zeta = c / (2 * math.sqrt(M * K))
    print(f"  {c:3.1f}  {zeta:6.3f}   {classify(c):<6}  {fmt(r1)}, {fmt(r2)}")
    assert abs(M * r1 * r1 + c * r1 + K) < 1e-9          # 근을 특성방정식에 대입
    assert abs(r1 + r2 + c / M) < 1e-9 and abs(r1 * r2 - K / M) < 1e-9   # 근과 계수의 관계
    sols[c] = solution(c)

print("해 y(t), 초기 조건 y(0) = %g, y'(0) = %g" % (Y0, V0))
print("    t " + "".join(f"   c={c:3.1f}" for c in C_LIST))
for i in range(9):
    t = 0.5 * i
    print(f"  {t:3.1f} " + "".join(f"  {sols[c](t):7.4f}" for c in C_LIST))
for c in C_LIST:
    y = sols[c]
    assert abs(y(0) - Y0) < 1e-12 and abs((y(1e-6) - y(-1e-6)) / 2e-6 - V0) < 1e-6
    assert all(abs(residual(c, y, 0.4 * j)) < 1e-4 for j in range(1, 11))   # 방정식을 만족

for c in C_LIST:
    if 0 < c * c < 4 * M * K:         # 부족감쇠: 감쇠 진동수와 포락선
        wd = roots(c)[0].imag
        print(f"c = {c:g}: 감쇠 각진동수 ω_d = {wd:.4f}, 주기 = {2 * math.pi / wd:.4f}, 포락선 e^({-c / (2 * M):g}t)")
        assert abs(wd - w0 * math.sqrt(1 - (c / (2 * math.sqrt(M * K))) ** 2)) < 1e-12
print(f"PASS 감쇠 계수 {len(C_LIST)}개의 특성근을 분류하고 해가 방정식과 초기 조건을 만족함을 확인")
