# 10주차 · 선 위의 위치(선형 참조)와 역 그래프의 최단경로(데이크스트라)
import heapq
import math

RIVER = [(0, 0), (30, 40), (90, 40), (90, 100)]      # 꺾은선(km 평면 좌표)
TOWN = (60, 50)                                      # 강가의 도시
RIDE, TRANSFER = 2, 4                                # 한 구간 2분, 환승 4분 (가상의 값)
LINES = {
    "1호선": ["시청", "종각", "종로3가"],
    "2호선": ["시청", "을지로입구", "을지로3가", "을지로4가", "동대문역사문화공원"],
    "3호선": ["종로3가", "을지로3가", "충무로"],
    "4호선": ["명동", "충무로", "동대문역사문화공원"],
    "5호선": ["광화문", "종로3가", "을지로4가", "동대문역사문화공원"],
}
START, GOAL = ("광화문", "5호선"), ("명동", "4호선")

seg = list(zip(RIVER, RIVER[1:]))
seg_len = [math.dist(a, b) for a, b in seg]
total = sum(seg_len)                                 # ST_Length

def locate(p):                           # ST_LineLocatePoint: 선에서 가장 가까운 곳의 비율(0~1)
    best = None
    for i, (a, b) in enumerate(seg):
        t = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / seg_len[i] ** 2
        t = min(1, max(0, t))            # 선분 밖으로 나가면 끝점으로 당긴다
        q = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
        if best is None or math.dist(p, q) < best[0]:
            best = (math.dist(p, q), (sum(seg_len[:i]) + t * seg_len[i]) / total, q)
    return best

def interpolate(f):                      # ST_LineInterpolatePoint: 비율 f 인 곳의 좌표
    left = f * total
    for (a, b), length in zip(seg, seg_len):
        if left <= length:
            return (a[0] + left / length * (b[0] - a[0]), a[1] + left / length * (b[1] - a[1]))
        left -= length

gap, frac, foot = locate(TOWN)
print(f"강의 길이 {total:g} km, 구간 {seg_len}")
print(f"도시 {TOWN} → 가장 가까운 곳 {foot}, 떨어진 거리 {gap:g} km, 비율 {frac:.4f} (시작점에서 {frac * total:g} km)")
print(f"비율 0.5 인 곳 {interpolate(0.5)}, 비율 0.25~0.75 구간의 길이 {0.5 * total:g} km")
assert total == 170 and (gap, foot) == (10, (60.0, 40.0)) and abs(frac - 80 / 170) < 1e-12
assert interpolate(0.5) == (65.0, 40.0) and locate(interpolate(0.3))[0] == 0

graph = {}                               # 노드 = (역, 호선), 간선 = 이웃 역 또는 같은 역의 환승
def link(u, v, cost):
    graph.setdefault(u, []).append((v, cost))
    graph.setdefault(v, []).append((u, cost))
for line, names in LINES.items():
    for a, b in zip(names, names[1:]):
        link((a, line), (b, line), RIDE)
nodes = sorted(graph)
for u in nodes:
    for v in nodes:
        if u < v and u[0] == v[0]:
            link(u, v, TRANSFER)

dist, prev, heap = {START: 0}, {}, [(0, START)]
while heap:
    d, u = heapq.heappop(heap)
    if d > dist[u]:
        continue                         # 더 짧은 길이 이미 확정된 노드
    print(f"  확정 {d:>2}분 {u[0]}({u[1]})")
    if u == GOAL:
        break
    for v, cost in graph[u]:
        if d + cost < dist.get(v, math.inf):
            dist[v], prev[v] = d + cost, u
            heapq.heappush(heap, (d + cost, v))
path, node = [GOAL], GOAL
while node != START:
    node = prev[node]
    path.append(node)
print(f"노드 {len(nodes)}개, 최단 {dist[GOAL]}분:", " → ".join(f"{n}({l})" for n, l in path[::-1]))
assert dist[GOAL] == 14 and len(path) == 7
print("PASS 선형 참조 비율 80/170 과 광화문→명동 최단 14분을 구했다")
