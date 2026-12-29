# 14주차 · 공간 분석: 모런 I(공간 자기상관)와 DBSCAN 군집
import math

GRIDS = {                                # 4x4 격자의 칸 값 (예: 칸마다 역의 수)
    "한쪽에 몰림": [[1, 1, 0, 0]] * 4,
    "바둑판": [[(r + c) % 2 for c in range(4)] for r in range(4)],
    "가운데 몰림": [[0, 0, 0, 0], [0, 3, 3, 0], [0, 3, 3, 0], [0, 0, 0, 0]],
    "흩어짐": [[1, 0, 0, 1], [0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 1]],
}
POINTS = [(1, 1), (2, 1), (1.5, 2), (2.5, 2.2), (8, 8), (8.5, 9), (9, 8.2), (9.4, 9.3), (5, 5), (3.4, 2.8), (12, 1)]
EPS, MINPOINTS = 1.5, 3                  # ST_ClusterDBSCAN(geom, eps := 1.5, minpoints := 3)


def morans_i(grid):                      # 이웃 = 변을 맞댄 칸(룩 인접), 가중치는 모두 1
    n_rows, n_cols = len(grid), len(grid[0])
    cells = [(r, c) for r in range(n_rows) for c in range(n_cols)]
    mean = sum(grid[r][c] for r, c in cells) / len(cells)
    z = {(r, c): grid[r][c] - mean for r, c in cells}
    cross = weights = 0
    for r, c in cells:
        for nb in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if nb in z:
                cross += z[(r, c)] * z[nb]
                weights += 1
    return len(cells) / weights * cross / sum(v * v for v in z.values()), weights


print("무늬          이웃 쌍(양방향)  모런 I")
moran = {}
for name, grid in GRIDS.items():
    moran[name], w = morans_i(grid)
    print(f"{name:<10} {w:>10} {moran[name]:>12.4f}")
assert abs(moran["한쪽에 몰림"] - 2 / 3) < 1e-12 and abs(moran["바둑판"] + 1) < 1e-12
assert moran["가운데 몰림"] > 0 > moran["흩어짐"]
print(f"값이 무작위로 놓였을 때의 기댓값 -1/(n-1) = {-1 / 15:.4f}")


def dbscan(points, eps, minpoints):      # 군집 번호는 0 부터, 잡음은 None (PostGIS 는 NULL)
    near = lambda i: [j for j in range(len(points)) if math.dist(points[i], points[j]) <= eps]   # 자신도 센다
    label, cluster = {}, 0
    for i in range(len(points)):
        if i in label or len(near(i)) < minpoints:
            continue                     # 이미 배정됐거나 핵심 점이 아니다
        label[i], queue = cluster, near(i)
        while queue:
            j = queue.pop()
            if j in label:
                continue
            label[j] = cluster           # 핵심 점에서 eps 안: 경계 점이라도 군집에 든다
            if len(near(j)) >= minpoints:
                queue += near(j)         # 핵심 점이면 계속 넓힌다
        cluster += 1
    return [label.get(i) for i in range(len(points))], cluster


labels, k = dbscan(POINTS, EPS, MINPOINTS)
print(f"DBSCAN eps={EPS}, minpoints={MINPOINTS}: 군집 {k}개, 잡음 {labels.count(None)}개")
for cid in list(range(k)) + [None]:
    print(f"  군집 {cid}: {[p for p, l in zip(POINTS, labels) if l == cid]}")
assert labels == [0, 0, 0, 0, 1, 1, 1, 1, None, 0, None]
loose, k2 = dbscan(POINTS, 3.5, MINPOINTS)
print(f"eps=3.5 로 키우면: 군집 {k2}개, 잡음 {loose.count(None)}개, 배정 {loose}")
assert k2 == 2 and loose.count(None) == 1 and loose[8] == 0
print("PASS 모런 I 2/3·-1 과 DBSCAN 군집 2개·잡음 2개를 확인했다")
