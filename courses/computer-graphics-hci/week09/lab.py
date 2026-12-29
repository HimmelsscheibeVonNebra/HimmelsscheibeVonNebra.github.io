# 9주차 · 조명과 셰이딩: 람베르트, 퐁, 블린–퐁 / 플랫, 고로, 퐁 셰이딩
from math import sqrt, isclose

KA, KD, KS, SHININESS = 0.1, 0.6, 0.3, 20              # 주변광, 확산, 정반사 계수와 광택 지수
LIGHT = (-1, 1, 1)                                     # 표면에서 광원으로 가는 방향 (왼쪽 위 앞)
VIEW = (0, 0, 1)                                       # 표면에서 눈으로 가는 방향 (직교 투영)
W, H, RADIUS = 30, 15, 0.9
RAMP = " .:-=+*#%@"


def dot(a, b): return sum(p * q for p, q in zip(a, b))
def unit(a): n = sqrt(dot(a, a)); return tuple(p / n for p in a)


def shade(n, l, v, blinn=True):                        # (세기, 확산 항, 정반사 항)
    n, l, v = unit(n), unit(l), unit(v)
    nl = dot(n, l)
    diffuse = KD * max(0.0, nl)
    if blinn:
        spec_cos = dot(n, unit(tuple(a + b for a, b in zip(l, v))))       # N·H, H 는 L 과 V 의 중간
    else:
        spec_cos = dot(tuple(2 * nl * a - b for a, b in zip(n, l)), v)   # R·V, R 은 L 의 반사
    specular = KS * max(0.0, spec_cos) ** SHININESS if nl > 0 else 0.0
    return KA + diffuse + specular, diffuse, specular


print("법선 N              N·L     확산    정반사(퐁)  정반사(블린)  세기(블린)")
h = unit(tuple(a + b for a, b in zip(unit(LIGHT), VIEW)))
for name, n in (("눈 쪽 (0,0,1)", (0, 0, 1)), ("광원 쪽 L", LIGHT), ("중간 벡터 H", h), ("반대쪽 (1,-1,0)", (1, -1, 0))):
    i_b, d, s_b = shade(n, LIGHT, VIEW)
    _, _, s_p = shade(n, LIGHT, VIEW, blinn=False)
    print(f"{name:14s}  {dot(unit(n), unit(LIGHT)):7.4f}  {d:6.4f}  {s_p:9.4f}  {s_b:10.4f}  {i_b:9.4f}")
center = shade((0, 0, 1), LIGHT, VIEW)
assert isclose(center[1], KD / sqrt(3)) and isclose(center[0], 0.4743, abs_tol=5e-5)
assert isclose(shade(LIGHT, LIGHT, VIEW)[1], KD)                 # N = L 이면 확산 항이 최대
assert isclose(shade(h, LIGHT, VIEW)[2], KS)                     # N = H 이면 블린 정반사가 최대
assert isclose(shade(h, LIGHT, VIEW, blinn=False)[2], KS)        # 그때 R = V 이므로 퐁 정반사도 최대
assert shade((1, -1, 0), LIGHT, VIEW)[0] == KA                   # 빛을 등지면 주변광만 남는다

for row in range(H):                                   # 구를 직교 투영으로 그린다
    y = 1 - (row + 0.5) / H * 2
    line = ""
    for col in range(W):
        x = (col + 0.5) / W * 2 - 1
        zz = RADIUS ** 2 - x * x - y * y
        i = shade((x, y, sqrt(zz)), LIGHT, VIEW)[0] if zz > 0 else None
        line += " " if i is None else RAMP[min(len(RAMP) - 1, int(i * len(RAMP)))]
    print(line.rstrip())

# 변 하나를 따라가며 셰이딩 방식 비교: 양 끝 법선이 ±45도, 빛과 눈은 정면
n0, n1, front = (-1, 0, 1), (1, 0, 1), (0, 0, 1)
i0, i1 = shade(n0, front, front)[0], shade(n1, front, front)[0]
print("  t    플랫    고로    퐁(법선 보간)")
rows = []
for k in range(5):
    t = k / 4
    gouraud = (1 - t) * i0 + t * i1                    # 꼭짓점에서 계산한 세기를 보간
    normal = tuple((1 - t) * a + t * b for a, b in zip(unit(n0), unit(n1)))
    phong = shade(normal, front, front)[0]             # 법선을 보간해 화소마다 계산
    print(f"{t:4.2f}  {i0:6.4f}  {gouraud:6.4f}  {phong:6.4f}")
    rows.append((gouraud, phong))
mid = rows[2]
assert isclose(mid[0], i0) and isclose(mid[1], KA + KD + KS)     # 가운데 하이라이트는 퐁 셰이딩에만 나타난다
print(f"PASS 구 중심 세기 {center[0]:.4f}, 변 가운데 고로 {mid[0]:.4f} / 퐁 {mid[1]:.4f}")
