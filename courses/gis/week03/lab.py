# 3주차 · 웹 메르카토르(EPSG:3857) 정변환·역변환과 위도에 따른 부풀림
import math

R = 6378137.0                            # WGS 84 긴반지름(m). 3857 은 이 반지름의 구를 쓴다
GWANGHWAMUN = (126.9769, 37.5708)        # 광화문점 (경도, 위도), EPSG:4326
GANGNAM = (127.0276, 37.4979)            # 강남점
LATS = [0, 37.5708, 60, 80]              # 부풀림을 견줄 위도


def forward(lon, lat):                   # ST_Transform(geom, 3857) 이 하는 계산
    x = R * math.radians(lon)
    y = R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    return x, y


def inverse(x, y):                       # ST_Transform(geom, 4326)
    return math.degrees(x / R), math.degrees(2 * math.atan(math.exp(y / R)) - math.pi / 2)


def shoelace(ring):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]))) / 2


x, y = forward(*GWANGHWAMUN)
lon, lat = inverse(x, y)
print(f"광화문점 4326 {GWANGHWAMUN} → 3857 ({x:.2f}, {y:.2f}) → 4326 ({lon:.4f}, {lat:.4f})")
assert abs(x - 14135003.85) < 0.01 and abs(y - 4518970.42) < 0.01   # 실습 DB 의 ST_Transform 결과
assert abs(lon - GWANGHWAMUN[0]) < 1e-9 and abs(lat - GWANGHWAMUN[1]) < 1e-9

x2, y2 = forward(*GANGNAM)
d3857 = math.hypot(x2 - x, y2 - y)
mid = math.radians((GWANGHWAMUN[1] + GANGNAM[1]) / 2)
print(f"광화문점-강남점 3857 평면 거리 {d3857:.1f} m, 1/cos(가운데 위도) = {1 / math.cos(mid):.3f}")
print(f"  cos(가운데 위도) 를 곱해 되돌린 근삿값 {d3857 * math.cos(mid):.1f} m")
assert abs(d3857 - 11686.8) < 0.1

print("위도    길이 배율 1/cos   면적 배율 1/cos²   0.01도 칸의 3857 넓이(km²)   cos² 을 곱한 값")
ratios = []
for phi in LATS:
    k = 1 / math.cos(math.radians(phi))
    cell = [forward(0, phi - 0.005), forward(0.01, phi - 0.005), forward(0.01, phi + 0.005), forward(0, phi + 0.005)]
    area = shoelace(cell) / 1e6
    ratios.append(area)
    print(f"{phi:>7.4f} {k:>10.4f} {k * k:>16.4f} {area:>18.4f} {area / (k * k):>16.4f}")
# 같은 0.01도 칸인데 3857 에서는 위도가 높을수록 넓게 그려진다 (실제 넓이는 오히려 줄어든다)
assert abs(1 / math.cos(math.radians(60)) - 2) < 1e-12
assert ratios[0] < ratios[1] < ratios[2] < ratios[3]
assert abs(ratios[2] / ratios[0] - 2) < 0.001

zone = int((GWANGHWAMUN[0] + 180) // 6) + 1          # UTM 구역 번호
print(f"UTM 구역 {zone} → 북반구 EPSG:{32600 + zone}")
assert zone == 52
print("PASS 광화문점의 3857 좌표와 위도별 길이·면적 배율을 계산했다")
