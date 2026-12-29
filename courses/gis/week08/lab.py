# 8주차 · 중간 종합: 손으로 적어 보낸 영업 구역(WKT)을 검사하고, 구역별 지점 수와 넓이를 구한다
import math
import re

R = 6371008.8
ZONES = {                                # EPSG:4326, 경도 위도 순서여야 한다
    "도심": "POLYGON((126.96 37.55, 127.00 37.55, 127.00 37.58, 126.96 37.58, 126.96 37.55))",
    "강남": "POLYGON((127.00 37.48, 127.11 37.48, 127.11 37.52, 127.00 37.52, 127.00 37.48))",
    "서부": "POLYGON((126.88 37.50, 126.95 37.57, 126.95 37.50, 126.88 37.57, 126.88 37.50))",
    "동북": "POLYGON((37.58 127.00, 37.58 127.08, 37.65 127.08, 37.65 127.00, 37.58 127.00))",
}
BRANCH = [("광화문점", 126.9769, 37.5708), ("강남점", 127.0276, 37.4979), ("신촌점", 126.9398, 37.5551),
          ("홍대입구점", 126.9238, 37.5575), ("건대입구점", 127.0700, 37.5403), ("잠실점", 127.1008, 37.5133),
          ("여의도점", 126.9245, 37.5219), ("명동점", 126.9840, 37.5636), ("성신여대점", 127.0160, 37.5925),
          ("구로디지털단지점", 126.8890, 37.5050), ("천호점", 127.1278, 37.5390), ("수유점", 127.0260, 37.6380)]


def ring_of(wkt):                        # 2주: WKT 읽기
    body = re.fullmatch(r"POLYGON\(\((.*)\)\)", wkt).group(1)
    return [tuple(float(v) for v in p.split()) for p in body.split(",")]


def turn(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def diagnose(ring):                      # 2주: 유효성, 3주: 좌표 범위로 순서가 뒤집힌 자료 찾기
    if any(abs(y) > 90 for _, y in ring):
        return "위도가 90도를 넘는다(경도·위도 순서가 뒤집힘)"
    seg = list(zip(ring, ring[1:]))
    for i in range(len(seg)):
        for j in range(i + 2, len(seg)):
            (a, b), (c, d) = seg[i], seg[j]
            if turn(a, b, c) * turn(a, b, d) < 0 and turn(c, d, a) * turn(c, d, b) < 0:
                return "자기 교차"
    return "유효"


def area_km2(ring):                      # 4주: 가운데 위도에서 편 평면에서 신발끈 공식
    lat0 = math.radians(sum(y for _, y in ring[:-1]) / (len(ring) - 1))
    xy = [(R * math.cos(lat0) * math.radians(x), R * math.radians(y)) for x, y in ring]
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(xy, xy[1:]))) / 2 / 1e6


def covers(ring, pt):                    # 5주: 광선 투사 (이 자료에는 경계 위의 점이 없다)
    x, y = pt
    return sum((y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1)
               for (x1, y1), (x2, y2) in zip(ring, ring[1:])) % 2 == 1


print("구역  진단                                   넓이(km²)  지점")
fixed, counted = {}, {}
for name, wkt in ZONES.items():
    ring = ring_of(wkt)
    why = diagnose(ring)
    if why.startswith("위도"):
        ring = [(y, x) for x, y in ring]             # ST_FlipCoordinates
    if why == "자기 교차":
        ring = [ring[0], ring[2], ring[1], ring[3], ring[0]]     # 꼭짓점 순서를 바로잡은 사각형
    assert diagnose(ring) == "유효"
    inside = [b[0] for b in BRANCH if covers(ring, (b[1], b[2]))]    # 7주: 구역별 집계
    fixed[name], counted[name] = area_km2(ring), inside
    print(f"{name}  {why:<34} {fixed[name]:>8.1f}  {inside}")

nowhere = [b[0] for b in BRANCH if not any(b[0] in v for v in counted.values())]
print("어느 구역에도 들지 않은 지점:", nowhere)
assert [len(v) for v in counted.values()] == [2, 2, 4, 2]
assert round(fixed["도심"], 1) == 11.8 and round(fixed["강남"], 1) == 43.2
assert sum(len(v) for v in counted.values()) + len(nowhere) == 12
print("PASS 구역 4개 가운데 2개를 바로잡고 지점 12곳을 구역별로 세었다")
