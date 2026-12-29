# 15주차: ST_DWithin 을 인덱스 조건으로 바꾸는 지원 함수와, 격자 히스토그램으로 추정하는 공간 선택도
import random

random.seed(7)
EXTENT, CELLS, N = 100.0, 5, 400                     # 100×100 영역을 5×5 칸으로 요약, 점 400개
blob = lambda: 30 + (random.random() + random.random() + random.random() - 1.5) * 16   # (30, 30) 근처에 몰린다
POINTS = ([(blob(), blob()) for _ in range(300)] +
          [(random.random() * EXTENT, random.random() * EXTENT) for _ in range(100)])
CENTER, RADIUS = (30.0, 30.0), 12.0

def support_rewrite(func, args):                     # 지원 함수: 함수 호출을 인덱스가 쓸 수 있는 조건으로 바꾼다
    if func != "ST_DWithin":
        return None
    geom, other, dist = args
    return f"{geom} && ST_Expand({other}, {dist})", f"{func}({geom}, {other}, {dist})"

def expand(pt, d):                                   # ST_Expand: 사방으로 d 만큼 넓힌 상자
    return pt[0] - d, pt[1] - d, pt[0] + d, pt[1] + d

def analyze(points):                                 # ANALYZE: 칸마다 들어 있는 점의 수를 센다
    hist = [[0] * CELLS for _ in range(CELLS)]
    size = EXTENT / CELLS
    for x, y in points:
        hist[int(y // size)][int(x // size)] += 1
    return hist

def selectivity(hist, box):                          # 질의 상자와 겹치는 칸의 값 × 겹친 비율을 더한다
    size, total = EXTENT / CELLS, 0.0
    for r in range(CELLS):
        for c in range(CELLS):
            w = min(box[2], (c + 1) * size) - max(box[0], c * size)
            h = min(box[3], (r + 1) * size) - max(box[1], r * size)
            if w > 0 and h > 0:
                total += hist[r][c] * (w * h) / (size * size)
    return total / sum(map(sum, hist))

index_cond, recheck = support_rewrite("ST_DWithin", ("a.geom", "'POINT(30 30)'", RADIUS))
box = expand(CENTER, RADIUS)
hist = analyze(POINTS)
sel = selectivity(hist, box)
uniform = (box[2] - box[0]) * (box[3] - box[1]) / EXTENT ** 2
in_box = [p for p in POINTS if box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]]
within = [p for p in in_box if (p[0] - CENTER[0]) ** 2 + (p[1] - CENTER[1]) ** 2 <= RADIUS ** 2]
print("인덱스 조건:", index_cond)
print("재검사 조건:", recheck)
print("히스토그램(아래 행이 y 가 작은 쪽):")
for row in reversed(hist):
    print("   " + " ".join(f"{v:4d}" for v in row))
print(f"질의 상자 {box}")
print(f"추정 행 수: 히스토그램 {sel * N:6.1f} · 균등 가정 {uniform * N:6.1f} · 실제 상자 안 {len(in_box)} · 거리 조건까지 {len(within)}")
assert index_cond == "a.geom && ST_Expand('POINT(30 30)', 12.0)"
assert sum(map(sum, hist)) == N and support_rewrite("ST_Area", ("a.geom",)) is None
assert abs(sel * N - len(in_box)) < abs(uniform * N - len(in_box))        # 히스토그램이 균등 가정보다 가깝다
assert len(within) <= len(in_box) and abs(uniform * N - 23.04) < 1e-9
print(f"PASS 재작성 후 인덱스 조건 생성 · 추정 {sel * N:.1f}행(균등 가정 23.0행) 대 실제 {len(in_box)}행 · 재검사 뒤 {len(within)}행")
