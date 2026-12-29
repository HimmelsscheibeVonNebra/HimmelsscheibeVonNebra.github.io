# 11주차 · 군집화: 초기 중심을 고정한 k-평균과 단일/완전 연결 계층적 군집화
import math

POINTS = [(1.0, 1.0), (1.5, 2.0), (3.0, 4.0), (5.0, 7.0), (3.5, 5.0), (4.5, 5.0), (3.5, 4.5)]
INIT = [(1.0, 1.0), (5.0, 7.0)]      # 초기 중심 (바꾸면 결과가 달라질 수 있다)
LINE = [0.0, 1.0, 3.0, 7.0, 8.0, 13.0]                    # 계층적 군집화에 쓰는 1차원 자료


def kmeans(points, centers):
    history = []
    while True:
        assign = [min(range(len(centers)), key=lambda j: math.dist(p, centers[j])) for p in points]   # 배정 단계
        sse = sum(math.dist(p, centers[a]) ** 2 for p, a in zip(points, assign))
        history.append((list(centers), assign, sse))
        new = []
        for j in range(len(centers)):                     # 갱신 단계: 중심 = 맡은 점들의 평균
            mine = [p for p, a in zip(points, assign) if a == j]
            new.append(tuple(sum(c) / len(mine) for c in zip(*mine)) if mine else centers[j])
        if new == centers:
            return history
        centers = new


history = kmeans(POINTS, INIT)
print("회  중심 0            중심 1            배정               SSE")
for t, (centers, assign, sse) in enumerate(history):
    cs = "  ".join(f"({c[0]:.3f}, {c[1]:.3f})" for c in centers)
    print(f"{t}   {cs}  {assign}  {sse:.4f}")
final_centers, final_assign, final_sse = history[-1]

# 초기값에 따라 다른 곳에 멈출 수 있다: 가로 4, 세로 1 인 직사각형의 네 꼭짓점
RECT = [(0.0, 0.0), (0.0, 1.0), (4.0, 0.0), (4.0, 1.0)]
good, bad = kmeans(RECT, [(0.0, 0.0), (4.0, 0.0)])[-1], kmeans(RECT, [(2.0, 0.0), (2.0, 1.0)])[-1]
print(f"직사각형: 초기 중심 (0,0),(4,0) -> 배정 {good[1]}, SSE {good[2]:.1f}")
print(f"직사각형: 초기 중심 (2,0),(2,1) -> 배정 {bad[1]}, SSE {bad[2]:.1f}  (지역 최적)")


def agglomerate(values, linkage):    # 가장 가까운 두 군집을 합치기를 반복한다
    clusters, merges = [[v] for v in values], []
    while len(clusters) > 1:
        def d(pair):
            a, b = clusters[pair[0]], clusters[pair[1]]
            return linkage([abs(x - y) for x in a for y in b])
        i, j = min(((i, j) for i in range(len(clusters)) for j in range(i + 1, len(clusters))), key=d)
        merges.append((d((i, j)), clusters[i] + clusters[j]))
        clusters = [c for k, c in enumerate(clusters) if k not in (i, j)] + [clusters[i] + clusters[j]]
    return merges


single, complete = agglomerate(LINE, min), agglomerate(LINE, max)
print("단계  단일 연결(가장 가까운 쌍)            완전 연결(가장 먼 쌍)")
for t, ((d1, c1), (d2, c2)) in enumerate(zip(single, complete), 1):
    print(f"{t}     거리 {d1:4.1f} {str(sorted(c1)):<28} 거리 {d2:4.1f} {sorted(c2)}")

sses = [h[2] for h in history]
assert sses == sorted(sses, reverse=True)                 # SSE 는 반복마다 늘지 않는다
assert final_assign == [0, 0, 1, 1, 1, 1, 1] and final_centers == [(1.25, 1.5), (3.9, 5.1)]
assert (good[2], bad[2]) == (1.0, 16.0)
assert [d for d, _ in single] == [1.0, 1.0, 2.0, 4.0, 5.0] and [d for d, _ in complete] == [1.0, 1.0, 3.0, 6.0, 13.0]
print(f"PASS k-평균 {len(history) - 1}회 갱신 뒤 중심 (1.25, 1.5), (3.9, 5.1), SSE {final_sse:.3f}; 단일 연결 마지막 병합 거리 5, 완전 연결 13")
