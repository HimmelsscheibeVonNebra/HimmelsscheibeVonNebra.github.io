# 7주차 · 계단·충격 입력과 합성곱
import math

M, C, K = 1.0, 3.0, 2.0                     # 질량-스프링-감쇠기: M y″ + C y′ + K y = f(t)
A = 1.0                                     # 펄스가 꺼지는 시각
EPS = 0.02                                  # 충격을 흉내 내는 좁은 펄스의 폭
DT = 0.01                                   # 합성곱 적분의 걸음
TIMES = [0.5, 1.0, 1.5, 2.0, 3.0, 5.0]

disc = C * C - 4 * M * K
assert disc > 0, "극점이 서로 다른 실수일 때만 다룬다(과감쇠)"
P1, P2 = (-C + math.sqrt(disc)) / (2 * M), (-C - math.sqrt(disc)) / (2 * M)
print(f"전달 함수 H(s) = 1/({M:g}s² + {C:g}s + {K:g}), 극점 {P1:g}, {P2:g}")
assert P1 < 0 and P2 < 0                    # 극점이 모두 왼쪽 반평면: 안정

u = lambda t: 1.0 if t >= 0 else 0.0                    # 단위 계단 함수
def h(t):                                               # 충격 응답: H(s) 의 역변환
    return (math.exp(P1 * t) - math.exp(P2 * t)) / (M * (P1 - P2)) if t >= 0 else 0.0
def step(t):                                            # 계단 응답: H(s)/s 의 역변환
    if t < 0:
        return 0.0
    return 1 / K + (math.exp(P1 * t) / P1 - math.exp(P2 * t) / P2) / (M * (P1 - P2))

def conv(f, t):                             # (h * f)(t) = ∫0^t h(t − τ) f(τ) dτ, 중점 공식
    n = round(t / DT)
    return sum(h(t - (k + 0.5) * DT) * f((k + 0.5) * DT) for k in range(n)) * DT

pulse = lambda t: u(t) - u(t - A)                       # 0 ≤ t < A 에서만 1
narrow = lambda t: (u(t) - u(t - EPS)) / EPS            # 넓이 1 인 좁은 펄스
print("        계단 입력 u(t)       펄스 u(t) − u(t−A)    좁은 펄스     충격 응답")
print("   t    합성곱    공식       합성곱    공식         합성곱        h(t)")
for t in TIMES:
    c_step, c_pulse, c_narrow = conv(u, t), conv(pulse, t), conv(narrow, t)
    e_pulse = step(t) - step(t - A)         # t-이동: u(t−A) 의 응답은 step(t−A)
    print(f"{t:4.1f} {c_step:9.5f} {step(t):9.5f}   {c_pulse:9.5f} {e_pulse:9.5f}   {c_narrow:9.5f} {h(t):11.5f}")
    assert abs(c_step - step(t)) < 1e-4
    assert abs(c_pulse - e_pulse) < 1e-4
    assert abs(c_narrow - h(t)) < 0.01      # 폭이 0 으로 가면 h(t) 가 된다

area = conv(u, 40.0)                        # ∫0^∞ h dt = H(0) = 1/K
print(f"충격 응답의 넓이 {area:.5f}, H(0) = 1/K = {1 / K:.5f}, 계단 응답의 최종값 {step(40.0):.5f}")
assert abs(area - 1 / K) < 1e-4
t_peak = math.log(P2 / P1) / (P1 - P2)      # h′(t) = 0 인 시각
print(f"충격 응답의 최댓값 h({t_peak:.4f}) = {h(t_peak):.4f}")
assert abs(h(t_peak + 1e-4) - h(t_peak - 1e-4)) < 1e-7
print("PASS 충격 응답과 입력의 합성곱이 계단·펄스 응답 공식과 일치, 좁은 펄스의 응답은 h(t) 에 수렴")
