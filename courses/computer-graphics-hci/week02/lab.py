# 2주차 · 선과 원의 래스터화: DDA, 브레젠험, 중점 원 알고리즘
X0, Y0, X1, Y1 = 0, 0, 7, 3       # 선분의 양 끝 (정수 화소 좌표)
RADIUS = 5                        # 원의 반지름


def dda(x0, y0, x1, y1):          # 실수 증분과 반올림
    steps = max(abs(x1 - x0), abs(y1 - y0))
    return [(int(x0 + (x1 - x0) * i / steps + 0.5), int(y0 + (y1 - y0) * i / steps + 0.5))
            for i in range(steps + 1)]


def bresenham_first_octant(x0, y0, x1, y1):   # 0 <= 기울기 <= 1, 정수 덧셈만
    dx, dy = x1 - x0, y1 - y0
    d, y, pts = 2 * dy - dx, y0, []
    print("  x  y   d(다음 화소를 고르는 판별값)")
    for x in range(x0, x1 + 1):
        pts.append((x, y))
        print(f"{x:3d}{y:3d}{d:4d}")
        if d > 0:
            y, d = y + 1, d - 2 * dx
        d += 2 * dy
    return pts


def bresenham(x0, y0, x1, y1):    # 모든 방향
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err, pts = dx - dy, []
    while True:
        pts.append((x0, y0))
        if (x0, y0) == (x1, y1):
            return pts
        e2 = 2 * err
        if e2 > -dy:
            err, x0 = err - dy, x0 + sx
        if e2 < dx:
            err, y0 = err + dx, y0 + sy


def circle(r):                    # 중점 원 알고리즘: 1/8 만 계산하고 대칭으로 채운다
    x, y, d, octant, pts = 0, r, 1 - r, [], set()
    while x <= y:
        octant.append((x, y))
        for a, b in ((x, y), (y, x)):
            pts |= {(a, b), (-a, b), (a, -b), (-a, -b)}
        d, y = (d + 2 * x + 3, y) if d < 0 else (d + 2 * (x - y) + 5, y - 1)
        x += 1
    return octant, pts


def show(pts, xs, ys):
    for y in ys:
        print("".join("#" if (x, y) in pts else "." for x in xs))


line = bresenham_first_octant(X0, Y0, X1, Y1)
show(set(line), range(X0, X1 + 1), range(Y0, Y1 + 1))
assert line == [(0, 0), (1, 0), (2, 1), (3, 1), (4, 2), (5, 2), (6, 3), (7, 3)]
assert line == bresenham(X0, Y0, X1, Y1) == dda(X0, Y0, X1, Y1)
assert len(line) == max(abs(X1 - X0), abs(Y1 - Y0)) + 1
back = bresenham(3, 7, 0, 0)      # 가파르고 거꾸로 가는 선
print("가파른 선 (3,7)->(0,0):", back)
assert len(back) == 8 and back[0] == (3, 7) and back[-1] == (0, 0)

octant, pts = circle(RADIUS)
print(f"반지름 {RADIUS} 의 1/8 호:", octant, "전체 화소", len(pts))
show(pts, range(-RADIUS, RADIUS + 1), range(-RADIUS, RADIUS + 1))
assert octant == [(0, 5), (1, 5), (2, 5), (3, 4)] and len(pts) == 28
assert all((y, x) in pts and (-x, y) in pts for x, y in pts)
print("PASS 브레젠험 8화소 = DDA, 가파른 선 8화소, 반지름 5 원 28화소")
