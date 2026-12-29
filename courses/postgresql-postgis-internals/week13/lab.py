# 13주차: 술어는 상자 검사로 먼저 거르고(단락), 거리는 선분 쌍을 모두 비교해 구한다
import math

POLYGON = [(0, 0), (6, 0), (6, 4), (3, 7), (0, 4), (0, 0)]            # 닫힌 고리
POINTS = {"p1": (3, 3), "p2": (5.5, 6), "p3": (9, 1), "p4": (0.5, 6.5), "p5": (3, 6.9), "p6": (-2, -2)}
LINE_A = [(0, 0), (4, 0), (4, 3)]
LINE_B = [(1, 5), (7, 5), (7, 1)]

def bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)

def boxes_overlap(a, b):               # 한 축이라도 떨어져 있으면 겹치지 않는다
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]

def point_in_polygon(p, ring):         # 오른쪽으로 쏜 반직선이 변을 홀수 번 건너면 안쪽
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < x1 + (p[1] - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside

def dist_pt_seg(p, a, b):              # 점에서 선분까지: 수선의 발이 선분 밖이면 가까운 끝점까지
    dx, dy = b[0] - a[0], b[1] - a[1]
    r = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    r = min(1.0, max(0.0, r))
    return math.hypot(p[0] - (a[0] + r * dx), p[1] - (a[1] + r * dy))

def segments_cross(a, b, c, d):
    side = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0

def min_distance(l1, l2):              # 모든 선분 쌍을 비교한다(무차별 방식)
    best, pairs = math.inf, 0
    for a, b in zip(l1, l1[1:]):
        for c, d in zip(l2, l2[1:]):
            pairs += 1
            if segments_cross(a, b, c, d):
                return 0.0, pairs
            best = min(best, dist_pt_seg(a, c, d), dist_pt_seg(b, c, d), dist_pt_seg(c, a, b), dist_pt_seg(d, a, b))
    return best, pairs

poly_box, exact_tests, inside = bbox(POLYGON), 0, []
print("점    좌표         상자 검사  정밀 검사  결과")
for name, p in POINTS.items():
    in_box = boxes_overlap(poly_box, (p[0], p[1], p[0], p[1]))
    hit = False
    if in_box:                         # 상자가 겹칠 때만 비싼 정밀 검사를 한다
        exact_tests += 1
        hit = point_in_polygon(p, POLYGON)
    if hit:
        inside.append(name)
    print(f"{name}  {str(p):12s} {'겹침' if in_box else '떨어짐':6s}  {'함' if in_box else '생략':4s}     {hit}")
d, pairs = min_distance(LINE_A, LINE_B)
cheb = max(abs(POINTS["p1"][0] - POINTS["p3"][0]), abs(POINTS["p1"][1] - POINTS["p3"][1]))
print(f"폴리곤 상자 {poly_box} · 정밀 검사 {exact_tests}번 · 안쪽 {inside}")
print(f"두 선의 최소 거리 {d:.4f} (선분 쌍 {pairs}개 비교) · p1–p3 유클리드 {math.dist(POINTS['p1'], POINTS['p3']):.4f}, 체비쇼프 {cheb}")
assert inside == ["p1", "p5"] and exact_tests == 4
assert abs(d - 2.0) < 1e-12 and pairs == 4
assert min_distance([(0, 0), (4, 4)], [(0, 4), (4, 0)])[0] == 0.0
assert abs(math.dist(POINTS["p1"], POINTS["p3"]) - 6.3246) < 1e-4 and cheb == 6
print("PASS 점 6개 중 상자 검사로 2개 탈락, 정밀 검사 4번에 안쪽 2개 · 최소 거리 2.0000")
