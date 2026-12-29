# 6주차 · 바운딩 박스로 걸러내고(filter) 정확한 거리로 정제한다(refine): R-tree 잎 노드의 모형
import heapq
import math
import random

N, LEAF, SEED = 200, 8, 6                # 점의 수, 잎 하나에 담는 점의 수, 난수 씨앗
CENTER, RADIUS = (50.0, 50.0), 15.0      # ST_DWithin(geom, CENTER, RADIUS)
K = 3                                    # ORDER BY geom <-> CENTER LIMIT K

rng = random.Random(SEED)
points = [(round(rng.uniform(0, 100), 1), round(rng.uniform(0, 100), 1)) for _ in range(N)]

# 잎 만들기: x 로 정렬해 세로 띠로 자르고, 띠 안에서 y 로 정렬해 LEAF 개씩 묶는다
n_leaf = math.ceil(N / LEAF)
strips = math.ceil(math.sqrt(n_leaf))
per_strip = strips * LEAF
by_x = sorted(points)
leaves = []
for i in range(0, N, per_strip):
    strip = sorted(by_x[i:i + per_strip], key=lambda p: p[1])
    for j in range(0, len(strip), LEAF):
        group = strip[j:j + LEAF]
        xs, ys = [p[0] for p in group], [p[1] for p in group]
        leaves.append(((min(xs), min(ys), max(xs), max(ys)), group))     # (MBR, 점들)
print(f"점 {N}개 → 잎 {len(leaves)}개 (잎마다 최대 {LEAF}개), 첫 잎의 MBR {leaves[0][0]}")


def overlaps(a, b):                      # && 연산자: 두 상자가 겹치는가
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]


dist = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1])
qbox = (CENTER[0] - RADIUS, CENTER[1] - RADIUS, CENTER[0] + RADIUS, CENTER[1] + RADIUS)
opened = [leaf for leaf in leaves if overlaps(leaf[0], qbox)]
read = [p for _, group in opened for p in group]
candidates = [p for p in read if overlaps((p[0], p[1], p[0], p[1]), qbox)]      # 걸러내기: 상자 안
answer = sorted(p for p in candidates if dist(p, CENTER) <= RADIUS)             # 정제: 원 안
brute = sorted(p for p in points if dist(p, CENTER) <= RADIUS)
print(f"반경 질의: 잎 {len(opened)}/{len(leaves)}개를 열어 점 {len(read)}개를 읽음")
print(f"  상자 후보 {len(candidates)}개 → 원 안 {len(answer)}개 (전수 검사는 거리 계산 {N}번)")
print(f"  후보 중 탈락 {len(candidates) - len(answer)}개: 상자의 네 귀퉁이에 있던 점")
assert answer == brute and len(read) < N


def box_dist(box, q):                    # 점에서 상자까지의 최소 거리 (상자 안이면 0)
    dx = max(box[0] - q[0], 0, q[0] - box[2])
    dy = max(box[1] - q[1], 0, q[1] - box[3])
    return math.hypot(dx, dy)


heap = [(box_dist(box, CENTER), 0, i) for i, (box, _) in enumerate(leaves)]      # 가까운 상자부터 연다
heapq.heapify(heap)
nearest, opened_knn = [], 0
while heap and len(nearest) < K:
    d, is_point, item = heapq.heappop(heap)
    if is_point:
        nearest.append((round(d, 2), item))
    else:
        opened_knn += 1
        for p in leaves[item][1]:
            heapq.heappush(heap, (dist(p, CENTER), 1, p))
print(f"최근접 {K}개: {nearest} — 잎 {opened_knn}개만 열었다")
assert [p for _, p in nearest] == sorted(points, key=lambda p: dist(p, CENTER))[:K]
print(f"PASS 반경 질의 {len(answer)}개와 최근접 {K}개가 전수 검사와 같다")
