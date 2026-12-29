# 4주차 · 같은 두 점의 거리를 네 가지로 잰다: 도, 구면(haversine), 국지 평면, 웹 메르카토르
import math

R = 6371008.8                            # 지구 평균 반지름(m)
R_MERC = 6378137.0
ORIGIN = ("광화문점", 126.9769, 37.5708)
TARGETS = [("광화문역", 126.976583333, 37.571583333), ("명동점", 126.9840, 37.5636),
           ("강남점", 127.0276, 37.4979), ("천호점", 127.1278, 37.5390)]


def degrees_distance(lon1, lat1, lon2, lat2):        # geometry(4326) 에 ST_Distance: 단위가 '도'
    return math.hypot(lon2 - lon1, lat2 - lat1)


def haversine(lon1, lat1, lon2, lat2):               # ST_DistanceSphere 의 계산
    p1, p2 = math.radians(lat1), math.radians(lat2)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def local_plane(lon1, lat1, lon2, lat2):             # 가운데 위도에서 편 평면: 동서는 cos 만큼 줄인다
    mid = math.radians((lat1 + lat2) / 2)
    return math.hypot(R * math.cos(mid) * math.radians(lon2 - lon1), R * math.radians(lat2 - lat1))


def mercator(lon1, lat1, lon2, lat2):                # 3857 로 바꾼 뒤 ST_Distance
    y = lambda lat: R_MERC * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    return math.hypot(R_MERC * math.radians(lon2 - lon1), y(lat2) - y(lat1))


def azimuth(lon1, lat1, lon2, lat2):                 # 북쪽에서 시계 방향으로 잰 각(도)
    mid = math.radians((lat1 + lat2) / 2)
    return math.degrees(math.atan2(math.cos(mid) * (lon2 - lon1), lat2 - lat1)) % 360


_, lon0, lat0 = ORIGIN
print(f"{ORIGIN[0]} 에서     도         구면 m    국지평면 m    3857 m   배율   방위각")
rows = {}
for name, lon, lat in TARGETS:
    d = degrees_distance(lon0, lat0, lon, lat)
    s, p, m = haversine(lon0, lat0, lon, lat), local_plane(lon0, lat0, lon, lat), mercator(lon0, lat0, lon, lat)
    rows[name] = (d, s, p, m)
    print(f"  {name:<6} {d:>9.6f} {s:>11.1f} {p:>11.1f} {m:>10.1f} {m / s:>6.3f} {azimuth(lon0, lat0, lon, lat):>7.1f}")

assert round(rows["강남점"][0], 6) == 0.088797          # 실습 DB: 4326 에서의 ST_Distance
assert round(rows["광화문역"][1], 1) == 91.5            # 실습 DB: ST_DistanceSphere
assert all(abs(s - p) < 0.01 for _, s, p, _ in rows.values())   # 이 범위에서는 평면 근사가 1 cm 안
assert all(1.25 < m / s < 1.27 for _, s, _, m in rows.values())  # 3857 은 약 26% 길게 나온다

one_lon = haversine(126.9769, 37.5708, 126.9869, 37.5708)
one_lat = haversine(126.9769, 37.5708, 126.9769, 37.5808)
print(f"광화문점에서 경도 0.01도 = {one_lon:.1f} m, 위도 0.01도 = {one_lat:.1f} m (구면)")
assert one_lon < one_lat

path = [ORIGIN] + [TARGETS[1], TARGETS[2]]             # 광화문점 → 명동점 → 강남점
length = sum(haversine(a[1], a[2], b[1], b[2]) for a, b in zip(path, path[1:]))
print(f"꺾은선 광화문점→명동점→강남점 길이 {length:.1f} m (직선 {rows['강남점'][1]:.1f} m)")
assert length > rows["강남점"][1]
print("PASS 도·구면·평면·3857 거리를 견주고 꺾은선 길이를 구했다")
