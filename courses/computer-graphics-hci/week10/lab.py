# 10주차 · 보간: 텍스처 필터링(최근접, 쌍선형, 밉맵)과 베지에 곡선(드 카스텔조)
from fractions import Fraction as Fr
from math import comb, floor, log2

TEX = [[100 * ((i + j) % 2) for i in range(4)] for j in range(4)]   # 4x4 체커 무늬 (0 과 100), TEX[행][열]
UV = (0.3, 0.45)                                        # 표본을 뽑을 텍스처 좌표
CONTROL = [(0, 0), (1, 3), (4, 3), (5, 0)]              # 3차 베지에 곡선의 제어점
T = Fr(1, 2)
RAMP = " .:-=+*#%@"


def lerp(a, b, t): return a + (b - a) * t

def texel(tex, i, j):                                   # 가장자리 밖은 가장자리 값으로
    n = len(tex)
    return tex[min(n - 1, max(0, j))][min(n - 1, max(0, i))]


def nearest(tex, u, v):
    return texel(tex, floor(u * len(tex)), floor(v * len(tex)))


def bilinear(tex, u, v):                                # 텍셀 중심은 (i + 0.5) / n
    x, y = u * len(tex) - 0.5, v * len(tex) - 0.5
    i, j = floor(x), floor(y)
    fx, fy = x - i, y - j
    top = lerp(texel(tex, i, j), texel(tex, i + 1, j), fx)
    bottom = lerp(texel(tex, i, j + 1), texel(tex, i + 1, j + 1), fx)
    return lerp(top, bottom, fy), (i, j, fx, fy, top, bottom)


def half(tex):                                          # 밉맵 다음 수준: 2x2 평균
    n = len(tex) // 2
    return [[sum(tex[2 * j + b][2 * i + a] for a in (0, 1) for b in (0, 1)) / 4 for i in range(n)] for j in range(n)]


def de_casteljau(points, t):                            # 이웃 점끼리의 선형 보간을 되풀이한다
    levels = [points]
    while len(levels[-1]) > 1:
        p = levels[-1]
        levels.append([tuple(lerp(a, b, t) for a, b in zip(p[k], p[k + 1])) for k in range(len(p) - 1)])
    return levels


value, (i, j, fx, fy, top, bottom) = bilinear(TEX, *UV)
print(f"(u,v)={UV}: 최근접 {nearest(TEX, *UV)}, 쌍선형 i={i} j={j} fx={fx:.1f} fy={fy:.1f} 위 {top:.0f} 아래 {bottom:.0f} -> {value:.0f}")
assert nearest(TEX, *UV) == 0 and round(value, 9) == 42
assert bilinear(TEX, 0.375, 0.375)[0] == 0 and bilinear(TEX, 0.5, 0.375)[0] == 50   # 텍셀 중심과 두 텍셀 사이
print("16x8 로 확대:   최근접            쌍선형")
for r in range(8):
    v = (r + 0.5) / 8
    row = [[f(TEX, (c + 0.5) / 16, v) for c in range(16)] for f in (nearest, lambda t, a, b: bilinear(t, a, b)[0])]
    print("              |" + "| |".join("".join(RAMP[int(x * 0.099)] for x in part) for part in row) + "|")
level1, skipped = half(TEX), [[TEX[2 * j][2 * i] for i in range(2)] for j in range(2)]
print(f"2x2 로 축소: 한 칸 건너 뽑기 {skipped}, 밉맵 1수준 {level1}, 2수준 {half(level1)}")
print("화소 하나가 덮는 텍셀 폭 4 -> 밉맵 수준 log2(4) =", log2(4))
assert skipped == [[0, 0], [0, 0]] and level1 == [[50, 50], [50, 50]] and half(level1) == [[50]]

levels = de_casteljau(CONTROL, T)
for k, pts in enumerate(levels):
    print(f"드 카스텔조 {k}단계:", " ".join(f"({float(x):g}, {float(y):g})" for x, y in pts))
point = levels[-1][0]
bern = tuple(sum(comb(3, k) * (1 - T) ** (3 - k) * T ** k * p[a] for k, p in enumerate(CONTROL)) for a in (0, 1))
assert point == bern == (Fr(5, 2), Fr(9, 4))            # 번스타인 다항식과 같은 점
assert [lv[0] for lv in levels] == [(0, 0), (Fr(1, 2), Fr(3, 2)), (Fr(3, 2), Fr(9, 4)), (Fr(5, 2), Fr(9, 4))]
curve = {(round(4 * float(x)), round(2 * float(y))) for x, y in (de_casteljau(CONTROL, Fr(k, 40))[-1][0] for k in range(41))}
for gy in range(6, -1, -1):
    print("".join("C" if (gx / 4, gy / 2) in CONTROL else "*" if (gx, gy) in curve else "." for gx in range(21)))
assert (0, 0) in curve and (20, 0) in curve and (10, 4) in curve and max(y for _, y in curve) == 4
print("PASS 쌍선형 42, 밉맵 평균 50, B(1/2) = (2.5, 2.25) = 번스타인 계산")
