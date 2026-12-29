# 9주차 · 새 도형 만들기: 버퍼(ST_Buffer), 겹친 넓이(ST_Intersection), 볼록 껍질, 단순화(ST_Simplify)
import math

R = 6371008.8
RADIUS = 2000.0                          # 상권 버퍼의 반지름(m)
A, B = (126.9769, 37.5708), (126.9840, 37.5636)      # 광화문점, 명동점
LINE = [(0, 0), (1, 0.2), (2, -0.1), (3, 1.5), (4, 1.4), (5, 3.0), (6, 0.4), (7, 0.1), (8, 0)]
SITES = [(0, 0), (4, 0), (4, 3), (0, 3), (2, 1), (1, 2), (3, 2), (2, 4)]

def shoelace(ring):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]))) / 2

def buffer(cx, cy, r, quad_segs=8):      # 원을 4*quad_segs 각형으로 근사한다 (꼭짓점은 원 위)
    n = 4 * quad_segs
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

print("quad_segs 꼭짓점  넓이/πr²")
for q in (1, 2, 8, 32):
    print(f"{q:>6} {4 * q:>8} {shoelace(buffer(0, 0, 1, q)) / math.pi:>10.4f}")
assert round(shoelace(buffer(0, 0, 1, 8)), 4) == 3.1214          # 기본값 8: 원보다 0.6% 작다

# 두 지점을 미터 평면에 옮긴다 (5179 로 ST_Transform 하는 대신 쓰는 국지 평면)
lat0 = math.radians((A[1] + B[1]) / 2)
to_m = lambda p: (R * math.cos(lat0) * math.radians(p[0] - A[0]), R * math.radians(p[1] - A[1]))
(ax, ay), (bx, by) = to_m(A), to_m(B)
d = math.hypot(bx - ax, by - ay)
lens = 2 * RADIUS ** 2 * math.acos(d / (2 * RADIUS)) - d / 2 * math.sqrt(4 * RADIUS ** 2 - d ** 2)
step, hits = 50, 0                       # 50 m 격자점을 세어 검산한다
for i in range(-60, 60):
    for j in range(-60, 60):
        x, y = (i + 0.5) * step, (j + 0.5) * step
        hits += math.hypot(x - ax, y - ay) <= RADIUS and math.hypot(x - bx, y - by) <= RADIUS
circle = math.pi * RADIUS ** 2
print(f"두 지점 사이 {d:.0f} m, 겹친 넓이 {lens / 1e6:.2f} km² (격자 검산 {hits * step ** 2 / 1e6:.2f}), 한 원의 {lens / circle:.0%}")
print(f"넓이의 합 {2 * circle / 1e6:.2f} km², 합친 도형(ST_Union) {(2 * circle - lens) / 1e6:.2f} km²")
assert abs(hits * step ** 2 - lens) / lens < 0.01

def hull(points):                        # 볼록 껍질 (단조 사슬)
    pts, out = sorted(set(points)), []
    for seq in (pts, pts[::-1]):
        part = []
        for p in seq:
            while len(part) >= 2 and (part[-1][0] - part[-2][0]) * (p[1] - part[-2][1]) <= (part[-1][1] - part[-2][1]) * (p[0] - part[-2][0]):
                part.pop()
            part.append(p)
        out += part[:-1]
    return out

h = hull(SITES)
print(f"볼록 껍질 꼭짓점 {h}, 넓이 {shoelace(h)}")
assert h == [(0, 0), (4, 0), (4, 3), (2, 4), (0, 3)] and shoelace(h) == 14.0

def simplify(line, tol):                 # 더글러스-포이커: 양 끝을 잇는 선에서 가장 먼 점이 tol 이하면 버린다
    (x1, y1), (x2, y2) = line[0], line[-1]
    far = lambda p: abs((x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1)) / math.hypot(x2 - x1, y2 - y1)
    k = max(range(1, len(line) - 1), key=lambda i: far(line[i]), default=None)
    if k is None or far(line[k]) <= tol:
        return [line[0], line[-1]]
    return simplify(line[:k + 1], tol)[:-1] + simplify(line[k:], tol)

kept = {}
for tol in (0.2, 0.5, 1.0, 3.5):
    kept[tol] = simplify(LINE, tol)
    print(f"허용 오차 {tol}: 점 {len(LINE)} → {len(kept[tol])}개 {kept[tol]}")
assert [len(v) for v in kept.values()] == sorted((len(v) for v in kept.values()), reverse=True)
assert kept[3.5] == [(0, 0), (8, 0)] and (5, 3.0) in kept[1.0]
print("PASS 버퍼 넓이, 겹친 넓이, 볼록 껍질, 단순화 결과를 검산했다")
