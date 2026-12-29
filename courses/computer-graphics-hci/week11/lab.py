# 11주차 · 광선 추적: 광선-구 교차, 그림자, 반사 (화소마다 광선 하나)
from math import sqrt, isclose

W, H, FOCAL = 40, 16, 1.5                              # 문자 칸 수, 눈에서 화면까지의 거리
SPHERES = [((0, 0, -3), 1.0, 0.4),                     # (중심, 반지름, 반사율): 가운데 공
           ((1.6, -0.5, -2.2), 0.5, 0.0),              # 작은 공
           ((0, -101, -3), 100.0, 0.0)]                # 아주 큰 구 = 바닥 (y = -1 근처)
TO_LIGHT = (-1, 1, 1)                                  # 광원 방향 (평행광)
AMBIENT, MAX_DEPTH = 0.1, 1
RAMP = " .:-=+*#%@"
counts = {"1차": 0, "그림자": 0, "반사": 0}

def dot(a, b): return sum(p * q for p, q in zip(a, b))
def sub(a, b): return tuple(p - q for p, q in zip(a, b))
def along(o, d, t): return tuple(p + t * q for p, q in zip(o, d))
def unit(a): n = sqrt(dot(a, a)); return tuple(p / n for p in a)
def quadratic(o, d, center, radius):                   # |o + t d - c|^2 = r^2 (d 는 단위 벡터) -> t^2 + 2bt + c = 0
    oc = sub(o, center)
    b = dot(oc, d)
    return b, b * b - (dot(oc, oc) - radius ** 2)      # b 와 판별식 b^2 - c

def hit_sphere(o, d, center, radius):
    b, disc = quadratic(o, d, center, radius)
    if disc < 0:
        return None
    t = -b - sqrt(disc)                                # 가까운 쪽 교점
    return t if t > 1e-6 else None
def nearest_hit(o, d):
    hits = [(t, s) for s in SPHERES if (t := hit_sphere(o, d, s[0], s[1])) is not None]
    return min(hits, default=None)
def in_shadow(p):                                      # 광원 쪽으로 쏜 광선이 무엇에든 막히는가
    counts["그림자"] += 1
    return nearest_hit(p, L) is not None

def trace(o, d, depth=0):
    hit = nearest_hit(o, d)
    if hit is None:
        return 0.0                                     # 배경
    t, (center, radius, reflect) = hit
    n = unit(sub(along(o, d, t), center))
    p = along(along(o, d, t), n, 1e-4)                 # 자기 자신과 다시 만나지 않게 살짝 띄운다
    local = AMBIENT + (0.0 if in_shadow(p) else 0.8 * max(0.0, dot(n, L)))
    if reflect > 0 and depth < MAX_DEPTH:
        counts["반사"] += 1
        r = sub(d, tuple(2 * dot(d, n) * c for c in n))   # 반사 방향 r = d - 2(d·n)n
        return (1 - reflect) * local + reflect * trace(p, r, depth + 1)
    return local

L = unit(TO_LIGHT)
print("광선-구 교차 (가운데 공): 방향, 판별식, t")
for d in ((0, 0, -1), unit((1, 0, -3)), unit((1, 0, -2))):
    disc = quadratic((0, 0, 0), d, *SPHERES[0][:2])[1]
    t = hit_sphere((0, 0, 0), d, *SPHERES[0][:2])
    print(f"  ({d[0]:.3f}, {d[1]:.3f}, {d[2]:.3f})  {disc:7.4f}  {'빗나감' if t is None else f'{t:.4f}'}")
assert isclose(hit_sphere((0, 0, 0), (0, 0, -1), (0, 0, -3), 1.0), 2.0) and t is None
assert in_shadow((1, -1, -4)) and not in_shadow((-2, -1, -3))    # 공의 그림자가 떨어지는 바닥
counts["그림자"] = 0
for row in range(H):
    y = 1 - (row + 0.5) / H * 2
    line = ""
    for col in range(W):
        counts["1차"] += 1
        i = trace((0, 0, 0), unit(((col + 0.5) / W * 2 - 1, y, -FOCAL)))
        line += RAMP[min(len(RAMP) - 1, int(i * len(RAMP)))]
    print(line.rstrip())
print("광선 수:", counts, " 화소 수:", W * H)
center = trace((0, 0, 0), (0, 0, -1))
assert isclose(center, 0.6 * (AMBIENT + 0.8 / sqrt(3)) + 0.4 * 0.0)   # 정면 반사 광선은 배경으로 나간다
assert counts["1차"] == W * H and counts["그림자"] > counts["반사"] > 0
print(f"PASS 정면 교점 t = 2, 그림자 판정, 가운데 화소 세기 {center:.4f}")
