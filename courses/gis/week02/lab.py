# 2주차 · WKT 를 읽고 고리의 넓이·방향·유효성을 검사한다 (ST_GeomFromText, ST_Area, ST_IsValid 의 모형)
import re

SHAPES = [
    "POINT(126.9769 37.5708)",
    "LINESTRING(0 0, 3 4, 6 4)",
    "POLYGON((0 0, 4 0, 4 3, 0 3, 0 0))",
    "POLYGON((0 0, 4 0, 4 3, 0 3, 0 0), (1 1, 1 2, 2 2, 2 1, 1 1))",
    "POLYGON((0 0, 2 2, 2 0, 0 2, 0 0))",          # 나비넥타이: 변이 서로 엇갈린다
]

def parse_wkt(wkt):
    m = re.fullmatch(r"\s*(POINT|LINESTRING|POLYGON)\s*\((.*)\)\s*", wkt)
    if not m:
        raise ValueError("읽을 수 없는 WKT: " + wkt)
    kind, body = m.group(1), m.group(2)
    points = lambda s: [tuple(float(v) for v in p.split()) for p in s.split(",")]
    if kind == "POLYGON":
        return kind, [points(r) for r in re.findall(r"\(([^()]*)\)", body)]
    return kind, points(body)

def signed_area(ring):                   # 신발끈 공식. 양수면 반시계 방향
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:])) / 2

def turn(a, b, c):                       # 외적의 부호: a→b→c 가 왼쪽으로 꺾이면 양수
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

def crossing(ring):                      # 이웃하지 않은 두 변이 엇갈리는 곳을 찾는다
    seg = list(zip(ring, ring[1:]))
    for i in range(len(seg)):
        for j in range(i + 2, len(seg)):
            (a, b), (c, d) = seg[i], seg[j]
            if turn(a, b, c) * turn(a, b, d) < 0 and turn(c, d, a) * turn(c, d, b) < 0:
                t = turn(c, d, a) / (turn(c, d, a) - turn(c, d, b))
                return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
    return None

def check_ring(ring):
    if len(ring) < 4 or ring[0] != ring[-1]:
        return "고리가 닫히지 않았다"
    hit = crossing(ring)
    return f"자기 교차 {hit}" if hit else "유효"

report = []
for wkt in SHAPES:
    kind, coords = parse_wkt(wkt)
    if kind != "POLYGON":
        print(f"{kind:<10} 점 {len(coords)}개")
        continue
    areas = [signed_area(r) for r in coords]
    area = abs(areas[0]) - sum(abs(a) for a in areas[1:])
    reason = "; ".join(sorted({check_ring(r) for r in coords}))
    direction = ["반시계" if a > 0 else "시계" if a < 0 else "없음" for a in areas]
    print(f"{kind:<10} 고리 {len(coords)}개 점 {sum(len(r) for r in coords)}개 방향 {direction} 넓이 {area:g} → {reason}")
    report.append((area, reason))

assert parse_wkt(SHAPES[1]) == ("LINESTRING", [(0.0, 0.0), (3.0, 4.0), (6.0, 4.0)])
assert report[0] == (12.0, "유효") and report[1] == (11.0, "유효")
assert report[2] == (0.0, "자기 교차 (1.0, 1.0)")
assert check_ring([(0, 0), (3, 0), (3, 3), (0, 1)]) == "고리가 닫히지 않았다"
# 고친 결과는 (1,1) 에서 만나는 삼각형 두 개다. 넓이를 따로 재어 더한다.
fixed = [[(0, 0), (1, 1), (0, 2), (0, 0)], [(1, 1), (2, 2), (2, 0), (1, 1)]]
print("삼각형 두 개로 나눈 넓이:", [abs(signed_area(r)) for r in fixed])
assert sum(abs(signed_area(r)) for r in fixed) == 2.0
print("PASS WKT 5개를 읽어 넓이 12·11 과 자기 교차 (1, 1) 을 찾았다")
