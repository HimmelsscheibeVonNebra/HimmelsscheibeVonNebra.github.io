# 1주차 · 지점 레이어를 좌표로 읽는다: ST_AsText, ST_X, ST_Y, ST_Extent 의 모형
import math

# branch 테이블 (번호, 이름, 개점 연도, 경도 x, 위도 y) — 좌표계는 EPSG:4326
BRANCH = [
    (1, "광화문점", 2001, 126.9769, 37.5708), (2, "강남점", 2003, 127.0276, 37.4979),
    (3, "신촌점", 2002, 126.9398, 37.5551), (4, "홍대입구점", 2005, 126.9238, 37.5575),
    (5, "건대입구점", 2006, 127.0700, 37.5403), (6, "잠실점", 2004, 127.1008, 37.5133),
    (7, "여의도점", 2008, 126.9245, 37.5219), (8, "명동점", 2000, 126.9840, 37.5636),
    (9, "성신여대점", 2009, 127.0160, 37.5925), (10, "구로디지털단지점", 2010, 126.8890, 37.5050),
    (11, "천호점", 2012, 127.1278, 37.5390), (12, "수유점", 2015, 127.0260, 37.6380),
]
CELL = 0.1          # 격자 한 칸의 크기(도). 0.05 로 바꿔 본다.
MIN_LAT, MIN_YEAR = 37.55, 2005


def as_text(x, y):                       # ST_AsText(geom): 경도 위도 순서, 사이는 빈칸
    return f"POINT({x} {y})"


print("번호 이름               ST_AsText(geom)")
for bid, name, year, x, y in BRANCH[:4]:
    print(f"{bid:>3}  {name:<10} {as_text(x, y)}")

# ORDER BY ST_Y(geom) DESC LIMIT 1 과 같은 일
north = max(BRANCH, key=lambda b: b[4])
south = min(BRANCH, key=lambda b: b[4])
east = max(BRANCH, key=lambda b: b[3])
west = min(BRANCH, key=lambda b: b[3])
print("북", north[1], north[4], "| 남", south[1], south[4], "| 동", east[1], east[3], "| 서", west[1], west[3])

# ST_Extent(geom): 모든 점을 감싸는 상자
xmin, ymin, xmax, ymax = west[3], south[4], east[3], north[4]
print(f"범위 BOX({xmin} {ymin},{xmax} {ymax})  폭 경도 {xmax - xmin:.4f}도, 위도 {ymax - ymin:.4f}도")

# 속성 조건과 위치 조건을 한 질의에: WHERE ST_Y(geom) > 37.55 AND 개점 연도 >= 2005
picked = [b[1] for b in BRANCH if b[4] > MIN_LAT and b[2] >= MIN_YEAR]
print(f"위도 {MIN_LAT} 초과이고 {MIN_YEAR}년 이후 개점:", picked)

# 벡터 점을 격자 칸으로 세기 (래스터 맛보기)
cells = {}
for _, name, _, x, y in BRANCH:
    key = (math.floor(x / CELL), math.floor(y / CELL))
    cells[key] = cells.get(key, 0) + 1
cols = math.floor(xmax / CELL) - math.floor(xmin / CELL) + 1
rows = math.floor(ymax / CELL) - math.floor(ymin / CELL) + 1
print(f"칸 크기 {CELL}도: 범위를 덮는 칸 {cols}x{rows}={cols * rows}개, 점이 있는 칸 {len(cells)}개")
for (cx, cy), n in sorted(cells.items()):
    print(f"  칸 경도 {cx * CELL:.2f}~ 위도 {cy * CELL:.2f}~ : {n}곳")

assert as_text(126.9769, 37.5708) == "POINT(126.9769 37.5708)"
assert (north[1], south[1], east[1], west[1]) == ("수유점", "강남점", "천호점", "구로디지털단지점")
assert round(xmax - xmin, 4) == 0.2388 and round(ymax - ymin, 4) == 0.1401
assert sum(cells.values()) == len(BRANCH) == 12
print("PASS 지점 12곳의 좌표에서 끝 지점·범위·격자 개수를 구했다")
