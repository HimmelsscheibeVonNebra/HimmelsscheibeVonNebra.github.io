# 7주차 · 공간 조인과 집계: 지점 주변 역 세기(ST_DWithin)와 역마다 가장 가까운 지점(LATERAL + <->)
import math

R = 6371008.8
RADIUS = 1000                            # 미터. 500 이나 1500 으로 바꿔 본다
BRANCH = [("광화문점", 126.9769, 37.5708), ("명동점", 126.9840, 37.5636), ("강남점", 127.0276, 37.4979)]
STATION = [                              # (역 이름, 호선, 경도, 위도) — 환승역은 호선마다 한 행
    ("광화문", "5호선", 126.976583, 37.571583), ("시청", "1호선", 126.976944, 37.564722),
    ("시청", "2호선", 126.976944, 37.564722), ("종각", "1호선", 126.983056, 37.570278),
    ("을지로입구", "2호선", 126.9825, 37.566111), ("명동", "4호선", 126.986661, 37.560939),
    ("회현", "4호선", 126.978139, 37.558489), ("종로3가", "1호선", 126.991667, 37.57),
    ("종로3가", "3호선", 126.991667, 37.57), ("종로3가", "5호선", 126.991667, 37.57),
    ("을지로3가", "2호선", 126.992781, 37.566294), ("을지로3가", "3호선", 126.992781, 37.566294),
    ("강남", "2호선", 127.027583, 37.497928), ("역삼", "2호선", 127.036886, 37.500786),
    ("교대", "2호선", 127.013611, 37.493611), ("교대", "3호선", 127.013611, 37.493611),
]


def meters(lon1, lat1, lon2, lat2):      # geography 의 ST_Distance 대신 쓰는 구면 거리
    p1, p2 = math.radians(lat1), math.radians(lat2)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


# FROM branch b JOIN station s ON ST_DWithin(b.geom::geography, s.geom::geography, RADIUS)
joined = [(b[0], s[0], s[1], meters(b[1], b[2], s[2], s[3]))
          for b in BRANCH for s in STATION if meters(b[1], b[2], s[2], s[3]) <= RADIUS]
print(f"조인 결과 {len(joined)}행 (지점 {len(BRANCH)} x 역 {len(STATION)} = {len(BRANCH) * len(STATION)}쌍 가운데)")

# GROUP BY 지점: count(*) 와 count(DISTINCT 역 이름)
print("지점       역 행 수  역 이름 수  가장 먼 역(m)")
summary = {}
for name, _, _ in BRANCH:
    rows = [j for j in joined if j[0] == name]
    summary[name] = (len(rows), len({j[1] for j in rows}))
    print(f"{name:<8} {len(rows):>6} {summary[name][1]:>9} {max(j[3] for j in rows):>12.0f}")
rows_total = sum(v[0] for v in summary.values())
names_total = len({j[1] for j in joined})
print(f"행 수의 합 {rows_total}, 지점별 이름 수의 합 {sum(v[1] for v in summary.values())}, 전체에서 서로 다른 역 이름 {names_total}")
assert summary["광화문점"] == (5, 4) and summary["명동점"] == (11, 7) and summary["강남점"] == (2, 2)
assert rows_total == len(joined) == 18 and names_total == 10    # 두 지점에 함께 걸린 역은 두 번 세어진다

# 역마다 가장 가까운 지점: CROSS JOIN LATERAL (… ORDER BY b.geom <-> s.geom LIMIT 1)
assigned = {}
for s in {(s[0], s[2], s[3]) for s in STATION}:      # 역 이름마다 한 점
    best = min(BRANCH, key=lambda b: meters(b[1], b[2], s[1], s[2]))
    assigned.setdefault(best[0], []).append(s[0])
for name, _, _ in BRANCH:
    print(f"{name} 에 배정된 역 {len(assigned[name])}곳: {sorted(assigned[name])}")
assert sum(len(v) for v in assigned.values()) == len({s[0] for s in STATION}) == 11
assert sorted(assigned["강남점"]) == ["강남", "교대", "역삼"]
print("PASS 반경 조인 18행·서로 다른 역 10곳, 최근접 배정은 역 11곳을 빠짐없이 한 번씩 센다")
