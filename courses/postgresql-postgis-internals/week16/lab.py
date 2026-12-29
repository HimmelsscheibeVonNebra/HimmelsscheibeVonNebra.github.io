# 16주차: SELECT a.name FROM parcels a JOIN roads b ON ST_DWithin(a.geom, b.geom, 50) 한 줄의 여정
import math

DIST = 50.0
PARCELS = {"P1": (100, 120), "P2": (300, 420), "P3": (520, 180), "P4": (700, 520), "P5": (180, 300),
           "P6": (640, 330), "P7": (440, 145), "P8": (60, 640)}                        # 필지 대표점
ROADS = {"R1": [(0, 100), (400, 100)], "R2": [(300, 0), (300, 500)], "R3": [(500, 300), (800, 600)]}
LEAF_CAPACITY = 4                                    # 인덱스 리프 한 장에 들어가는 항목 수

def dist_pt_seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    r = min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - (a[0] + r * dx), p[1] - (a[1] + r * dy))

def overlaps(a, b):
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]

def union(boxes):
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))

def build_index(points):                             # x 순으로 묶은 2단 인덱스: 루트 + 리프 (키는 상자뿐)
    items = sorted(((x, y, x, y), name) for name, (x, y) in points.items())
    leaves = [items[i:i + LEAF_CAPACITY] for i in range(0, len(items), LEAF_CAPACITY)]
    return [(union([b for b, _ in leaf]), leaf) for leaf in leaves]

def index_scan(index, qbox, stats):                  # 겹치는 리프만 읽고, 상자가 겹치는 항목을 후보로 낸다
    stats["index_pages"] += 1                        # 루트
    for box, leaf in index:
        if overlaps(box, qbox):
            stats["index_pages"] += 1
            for ibox, name in leaf:
                if overlaps(ibox, qbox):
                    yield name

# 플래너: 지원 함수가 조인 조건을 "a.geom && ST_Expand(b.geom, 50)" + 원래 함수(재검사)로 바꾼다
index = build_index(PARCELS)
stats = {"index_pages": 0, "candidates": 0, "heap_fetches": 0, "rechecks": 0}
result = []
print("바깥(roads)  확장 상자                      후보(인덱스)   재검사 통과")
for road, (a, b) in ROADS.items():                   # 실행기: 중첩 루프의 바깥쪽은 roads 순차 스캔
    qbox = (min(a[0], b[0]) - DIST, min(a[1], b[1]) - DIST, max(a[0], b[0]) + DIST, max(a[1], b[1]) + DIST)
    cands = list(index_scan(index, qbox, stats))     # 안쪽은 parcels 의 공간 인덱스 스캔
    passed = []
    for name in cands:
        stats["heap_fetches"] += 1                   # 힙에서 실제 도형을 가져와
        stats["rechecks"] += 1                       # 정확한 거리로 다시 검사한다
        if dist_pt_seg(PARCELS[name], a, b) <= DIST:
            passed.append(name)
            result.append((name, road))
    stats["candidates"] += len(cands)
    print(f"{road}           {str(qbox):30s} {str(cands):14s} {passed}")

brute = [(p, r) for r, (a, b) in ROADS.items() for p, pt in PARCELS.items() if dist_pt_seg(pt, a, b) <= DIST]
total_pairs = len(PARCELS) * len(ROADS)
print(f"전수 검사 {total_pairs}쌍 → 인덱스 후보 {stats['candidates']}쌍 → 결과 {len(result)}쌍 · 인덱스 페이지 {stats['index_pages']}장")
print("결과:", sorted(result))
assert sorted(result) == sorted(brute) == [("P1", "R1"), ("P2", "R2"), ("P4", "R3")]
assert (total_pairs, stats["candidates"], stats["rechecks"]) == (24, 5, 5)
assert stats["index_pages"] == 7 and stats["candidates"] > len(result)             # 상자만 겹치고 실제로는 먼 후보가 있다 → 재검사가 필요
print("PASS 24쌍 가운데 인덱스가 5쌍만 남기고 재검사로 3쌍 확정 · 전수 검사와 같은 결과")
