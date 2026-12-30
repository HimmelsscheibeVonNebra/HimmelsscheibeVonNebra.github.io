# 17주차 · 복소함수와 복소 적분
import cmath
import math

Z0 = 1 + 2j                          # 코시–리만 방정식을 검사할 점
CENTER, RADIUS = 0, 1.0              # 적분 경로: 중심 CENTER, 반지름 RADIUS 인 반시계 방향 원
N = 64                               # 원 위의 표본 수
H = 1e-5
POLES = [(0, -0.5), (2, 0.5)]        # g 의 (극점, 유수). g 를 바꾸면 함께 고친다

def g(z):                            # 유수 정리를 확인할 함수
    return 1 / (z * (z - 2))

FUNCS = [("z²", lambda z: z * z), ("e^z", cmath.exp),
         ("z 의 켤레", lambda z: z.conjugate()), ("|z|²", lambda z: abs(z) ** 2 + 0j)]

def cauchy_riemann(f, z):            # u_x, v_y, u_y, −v_x 를 중심차분으로
    fx = (f(z + H) - f(z - H)) / (2 * H)
    fy = (f(z + 1j * H) - f(z - 1j * H)) / (2 * H)
    return fx.real, fy.imag, fy.real, -fx.imag

def contour(f, center=0, radius=1.0, n=N):   # ∮ f(z) dz, z = c + R e^(iθ), dz = iR e^(iθ) dθ
    total = 0
    for k in range(n):
        w = radius * cmath.exp(2j * math.pi * k / n)
        total += f(center + w) * 1j * w * (2 * math.pi / n)
    return total

tidy = lambda x, nd=6: round(x, nd) + 0.0                # −0.0 을 0.0 으로 찍기 위한 정리
r, theta = cmath.polar(1 + 1j)
print(f"1+i = {r:.4f}·e^(i·{theta:.4f}), (1+i)^8 = {(1 + 1j) ** 8:.1f}")
print(f"z0 = {Z0}   u_x       v_y       u_y      −v_x     판정")
verdict = {}
for name, f in FUNCS:
    ux, vy, uy, mvx = cauchy_riemann(f, Z0)
    verdict[name] = abs(ux - vy) < 1e-6 and abs(uy - mvx) < 1e-6
    print(f"{name:10s} {tidy(ux, 4):8.4f}  {tidy(vy, 4):8.4f}  {tidy(uy, 4):8.4f}  {tidy(mvx, 4):8.4f}   {'성립' if verdict[name] else '성립 안 함'}")
assert verdict["z²"] and verdict["e^z"] and not verdict["z 의 켤레"]

print("단위원 위의 ∮ zⁿ dz")
for n in range(-3, 3):
    val = contour(lambda z: z ** n)
    print(f"  n = {n:2d}: {tidy(val.real):9.6f} {tidy(val.imag):+9.6f}i")
    assert abs(val - (2j * math.pi if n == -1 else 0)) < 1e-9

val = contour(g, CENTER, RADIUS)
res_sum = sum(res for pole, res in POLES if abs(pole - CENTER) < RADIUS)
print(f"∮ g dz = {tidy(val.real):.6f} {tidy(val.imag):+.6f}i, 경로 안 유수의 합 = {res_sum}, 2πi·합 = {2 * math.pi * res_sum:+.6f}i")
assert abs(val - 2j * math.pi * res_sum) < 1e-6
res = contour(lambda z: cmath.exp(z) / z ** 2) / (2j * math.pi)
whole = contour(cmath.exp)
print(f"e^z/z² 의 z = 0 유수 = {res.real:.6f}, ∮ e^z dz = {abs(whole):.1e} (코시 적분 정리)")
assert abs(res - 1) < 1e-9 and abs(whole) < 1e-9
print(f"PASS 코시–리만 판정, ∮ dz/z = 2πi, ∮ g dz = 2πi·({res_sum}) = {tidy(val.imag, 4):+.4f}i")
