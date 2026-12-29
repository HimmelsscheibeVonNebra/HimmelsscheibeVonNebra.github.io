# 5주차 · 뷰잉과 투영: look-at, 원근 투영 행렬, 원근 나눗셈, 뷰포트
from math import tan, radians, sqrt, isclose

EYE, TARGET, UP = (0, 0, 3), (0, 0, 0), (0, 1, 0)     # 카메라 위치, 바라보는 점, 위쪽
FOVY, ASPECT, NEAR, FAR = 90, 1.0, 1, 10               # 세로 시야각(도), 가로/세로, 절단면
W, H = 31, 15                                          # 뷰포트 (문자 칸)
CUBE = [(x, y, z) for z in (1, -1) for y in (1, -1) for x in (-1, 1)]


def sub(a, b): return tuple(p - q for p, q in zip(a, b))
def dot(a, b): return sum(p * q for p, q in zip(a, b))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def unit(a): n = sqrt(dot(a, a)); return tuple(p / n for p in a)
def apply(m, v): return tuple(dot(row, v) for row in m)


def look_at(eye, target, up):                          # 세계 좌표 -> 카메라 좌표 (카메라는 -z 를 본다)
    f = unit(sub(target, eye))
    s = unit(cross(f, up))
    u = cross(s, f)
    nf = tuple(-c for c in f)
    return [s + (-dot(s, eye),), u + (-dot(u, eye),), nf + (dot(f, eye),), (0, 0, 0, 1)]


def perspective(fovy, aspect, n, f):                   # 카메라 좌표 -> 클립 좌표
    t = 1 / tan(radians(fovy) / 2)
    return [(t / aspect, 0, 0, 0), (0, t, 0, 0), (0, 0, (f + n) / (n - f), 2 * f * n / (n - f)), (0, 0, -1, 0)]


def project(p, view, proj):
    cam = apply(view, p + (1,))
    clip = apply(proj, cam)
    ndc = tuple(c / clip[3] for c in clip[:3])         # 원근 나눗셈
    col, row = int((ndc[0] + 1) / 2 * W), int((1 - ndc[1]) / 2 * H)   # 뷰포트: y 를 뒤집는다
    return cam, clip, ndc, (col, row)


view, proj = look_at(EYE, TARGET, UP), perspective(FOVY, ASPECT, NEAR, FAR)
print("꼭짓점        카메라 z  클립 w   NDC (x, y, z)             화면 (열, 행)")
screen = {}
for p in CUBE:
    cam, clip, ndc, cell = project(p, view, proj)
    screen[cell] = "F" if p[2] == 1 else "B"           # 앞면(z=+1)과 뒷면(z=-1)
    print(f"{str(p):13s} {cam[2]:6.1f}  {clip[3]:6.1f}   ({ndc[0]:7.4f}, {ndc[1]:7.4f}, {ndc[2]:6.4f})   {cell}")
for row in range(H):
    print("".join(screen.get((col, row), ".") for col in range(W)))

cam, clip, ndc, cell = project((1, 1, 1), view, proj)
assert isclose(clip[3], 2) and isclose(ndc[0], 0.5) and isclose(ndc[2], 1 / 9) and cell == (23, 3)
cam, clip, ndc, cell = project((1, 1, -1), view, proj)
assert isclose(clip[3], 4) and isclose(ndc[0], 0.25) and isclose(ndc[2], 2 / 3) and cell == (19, 5)
for z_cam, expected in ((-NEAR, -1), (-FAR, 1)):       # 절단면은 NDC z = -1, +1 로 간다
    c = apply(proj, (0, 0, z_cam, 1))
    assert isclose(c[2] / c[3], expected)
side = look_at((3, 0, 0), TARGET, UP)                  # 옆에서 보는 카메라
print("옆 카메라 (3,0,0) 에서 본 점 (1,0,0):", tuple(round(v, 6) + 0.0 for v in apply(side, (1, 0, 0, 1))[:3]))
assert all(isclose(a, b, abs_tol=1e-12) for a, b in zip(apply(side, (1, 0, 0, 1)), (0, 0, -2, 1)))
print("PASS 앞면 NDC ±0.5 (깊이 0.1111), 뒷면 ±0.25 (깊이 0.6667), 절단면 -1 과 +1")
