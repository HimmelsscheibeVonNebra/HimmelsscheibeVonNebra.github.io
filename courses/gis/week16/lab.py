# 16주차 · 기말 모의문제 채점기: 손으로 푼 답을 MY 에 적고 실행하면 9~14주의 계산으로 채점한다
import heapq
import math

MY = {"1 버퍼": 0.9003, "2 단순화": 3, "3 선형 참조": 0.7, "4 최단경로": 7,
      "5 래스터": 4, "6 타일": (873, 396), "7 모런 I": 0.3333}

# 문제 1 (9주). ST_Buffer(점, r, 2) 는 8각형이다. 넓이는 원의 몇 배인가?
n = 4 * 2
octagon = n / 2 * math.sin(2 * math.pi / n) / math.pi

# 문제 2 (9주). 허용 오차 1.0 으로 단순화하면 점이 몇 개 남는가?
LINE = [(0, 0), (2, 0.5), (4, 3), (6, 0.8), (8, 0)]
def simplify(line, tol):
    (x1, y1), (x2, y2) = line[0], line[-1]
    far = lambda p: abs((x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1)) / math.hypot(x2 - x1, y2 - y1)
    k = max(range(1, len(line) - 1), key=lambda i: far(line[i]), default=None)
    if k is None or far(line[k]) <= tol:
        return [line[0], line[-1]]
    return simplify(line[:k + 1], tol)[:-1] + simplify(line[k:], tol)
kept = simplify(LINE, 1.0)

# 문제 3 (10주). 선 (0 0, 6 0, 6 4) 에서 점 (7, 1) 에 가장 가까운 곳의 비율은? (ST_LineLocatePoint)
PATH, P = [(0, 0), (6, 0), (6, 4)], (7, 1)
best, done, total = None, 0.0, sum(math.dist(a, b) for a, b in zip(PATH, PATH[1:]))
for a, b in zip(PATH, PATH[1:]):
    t = ((P[0] - a[0]) * (b[0] - a[0]) + (P[1] - a[1]) * (b[1] - a[1])) / math.dist(a, b) ** 2
    t = min(1, max(0, t))
    q = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
    best = min(best or (math.inf, 0), (math.dist(P, q), (done + t * math.dist(a, b)) / total))
    done += math.dist(a, b)
fraction = best[1]

# 문제 4 (10주). 간선의 비용이 분일 때 S 에서 T 까지 가장 짧은 시간은?
EDGES = [("S", "A", 2), ("S", "B", 5), ("A", "B", 1), ("A", "C", 6), ("B", "C", 2), ("C", "T", 2), ("B", "T", 6)]
graph = {}
for u, v, w in EDGES:
    graph.setdefault(u, []).append((v, w))
    graph.setdefault(v, []).append((u, w))
dist, heap = {"S": 0}, [(0, "S")]
while heap:
    d, u = heapq.heappop(heap)
    for v, w in graph[u]:
        if d + w < dist.get(v, math.inf):
            dist[v] = d + w
            heapq.heappush(heap, (d + w, v))

# 문제 5 (12주). 지도 대수: 역 수가 2 이상이고 경사 등급이 1 인 칸은 몇 개인가?
COUNT = [[0, 2, 3], [1, 2, 0], [4, 2, 2]]
SLOPE = [[1, 1, 2], [1, 1, 1], [2, 1, 1]]
suitable = sum(c >= 2 and s == 1 for crow, srow in zip(COUNT, SLOPE) for c, s in zip(crow, srow))

# 문제 6 (13주). 강남점 (127.0276, 37.4979) 이 들어 있는 줌 10 타일의 x, y 는?
lon, lat, z = 127.0276, 37.4979, 10
tile = (int((lon + 180) / 360 * 2 ** z), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * 2 ** z))

# 문제 7 (14주). 한 줄로 늘어선 칸의 값이 1, 1, 0, 0 일 때 모런 I 는? (이웃 = 옆 칸)
STRIP = [1, 1, 0, 0]
mean = sum(STRIP) / len(STRIP)
z_ = [v - mean for v in STRIP]
pairs = [(i, j) for i in range(len(STRIP)) for j in (i - 1, i + 1) if 0 <= j < len(STRIP)]
moran = len(STRIP) / len(pairs) * sum(z_[i] * z_[j] for i, j in pairs) / sum(v * v for v in z_)

KEY = {"1 버퍼": round(octagon, 4), "2 단순화": len(kept), "3 선형 참조": fraction, "4 최단경로": dist["T"],
       "5 래스터": suitable, "6 타일": tile, "7 모런 I": round(moran, 4)}
print("문제          내 답            정답             판정")
score = 0
for q, key in KEY.items():
    ok = MY[q] == key if not isinstance(key, float) else abs(MY[q] - key) < 0.001
    score += ok
    print(f"{q:<10} {str(MY[q]):<14} {str(key):<14} {'맞음' if ok else '다시 풀기'}")
print(f"단순화로 남은 점 {kept}, S 에서의 최단 시간 {dict(sorted(dist.items()))}")
assert abs(fraction - 0.7) < 1e-12 and kept == [(0, 0), (4, 3), (8, 0)] and dist == {"S": 0, "A": 2, "B": 3, "C": 5, "T": 7}
assert score == len(KEY), "MY 의 답을 고친 뒤 다시 실행한다"
print(f"PASS 모의문제 {score}/{len(KEY)} — 버퍼·단순화·선형 참조·최단경로·래스터·타일·모런 I")
