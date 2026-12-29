# 13주차 · 지도 제작: 단계구분도의 계급 나누기와 웹 지도 타일 좌표(z/x/y)
import math

R = 6378137.0
VALUES = {"가": 2, "나": 3, "다": 3, "라": 4, "마": 5, "바": 6, "사": 8, "아": 9, "자": 12, "차": 15, "카": 21, "타": 40}
CLASSES = 4                              # 계급의 수
POINT = (126.9769, 37.5708)              # 광화문점
ZOOMS = [0, 8, 12, 16]


def equal_interval(values, k):           # 값의 범위를 같은 폭으로 자른다
    lo, hi = min(values), max(values)
    return [lo + (hi - lo) * i / k for i in range(1, k)]


def quantile(values, k):                 # 계급마다 같은 개수가 들어가게 자른다
    s = sorted(values)
    return [(s[len(s) * i // k - 1] + s[len(s) * i // k]) / 2 for i in range(1, k)]


def classify(v, breaks):                 # 경계값보다 작으면 아래 계급
    return sum(v >= b for b in breaks)


vals = list(VALUES.values())
count = {}
for name, breaks in (("등간격", equal_interval(vals, CLASSES)), ("분위수", quantile(vals, CLASSES))):
    count[name] = [sum(classify(v, breaks) == c for v in vals) for c in range(CLASSES)]
    print(f"{name}: 경계 {breaks} → 계급별 개수 {count[name]}")
assert count["등간격"] == [8, 2, 1, 1] and count["분위수"] == [3, 3, 3, 3]


def tile_of(lon, lat, z):                # 경위도 → 타일 번호. y 는 북쪽에서 0 부터
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return int(x), int(y)


def tile_envelope(z, x, y):              # ST_TileEnvelope(z, x, y): 타일의 3857 범위
    size = 2 * math.pi * R / 2 ** z
    xmin, ymax = -math.pi * R + x * size, math.pi * R - y * size
    return xmin, ymax - size, xmin + size, ymax


mx = R * math.radians(POINT[0])
my = R * math.log(math.tan(math.pi / 4 + math.radians(POINT[1]) / 2))
print("줌  타일 x/y        타일 수      타일 한 변(m)   픽셀 크기(m, 3857)   지상 거리(m, 광화문)")
tiles = {}
for z in ZOOMS:
    x, y = tile_of(*POINT, z)
    box = tile_envelope(z, x, y)
    px = (box[2] - box[0]) / 256
    tiles[z] = (x, y)
    print(f"{z:>2}  {x:>6}/{y:<6} {4 ** z:>12} {box[2] - box[0]:>14.1f} {px:>14.3f} {px * math.cos(math.radians(POINT[1])):>18.3f}")
    assert box[0] <= mx < box[2] and box[1] < my <= box[3]       # 점이 그 타일 안에 있다
assert tiles[0] == (0, 0) and tiles[12] == (3492, 1586)
assert tiles[16][0] // 16 == tiles[12][0] and tiles[16][1] // 16 == tiles[12][1]     # 줌이 4 오르면 번호는 16배

scale = 25000                            # 축척 1:25,000 종이 지도
print(f"축척 1:{scale}: 지도 4 cm = 실제 {4 * scale / 100000:g} km, 실제 500 m = 지도 {500 * 100 / scale:g} cm")
assert 4 * scale / 100000 == 1.0
print("PASS 등간격·분위수 계급과 광화문점의 타일 12/3492/1586 을 구했다")
