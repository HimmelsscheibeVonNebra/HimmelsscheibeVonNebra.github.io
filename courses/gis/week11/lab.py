# 11주차 · 데이터 교환: 좌표가 든 CSV 를 검사해 GeoJSON 으로 내보내고 다시 읽는다
import csv
import io
import json
import math

CSV_TEXT = '''id,name,address,lon,lat,monthly_rent_manwon
1,후보 A 왕십리,"서울 성동구 왕십리로 300, 1층",127.0370,37.5612,420
3,후보 C 사당,서울 동작구 동작대로 3,126.9816,37.4766,380
6,"후보 F ""터미널""",서울 서초구 신반포로 194,127.0045,37.5049,520
7,후보 G 마곡,서울 강서구 마곡중앙로 161,37.5603,126.8254,300
8,후보 H 미정,주소 확인 중,0,0,
11,후보 K 문정,서울 송파구 법원로 128,,,360
'''
SEOUL = (126.7, 37.4, 127.2, 37.7)       # 받아들일 범위 (경도 최소, 위도 최소, 경도 최대, 위도 최대)
DIGITS = 3                               # ST_AsGeoJSON(geom, 3) 처럼 소수 자릿수를 줄여 본다

def in_box(lon, lat):
    return SEOUL[0] <= lon <= SEOUL[2] and SEOUL[1] <= lat <= SEOUL[3]

def check(row):                          # 가져온 행의 좌표를 진단한다
    if row["lon"] == "" or row["lat"] == "":
        return "좌표 없음", None
    lon, lat = float(row["lon"]), float(row["lat"])
    if (lon, lat) == (0, 0):
        return "(0, 0): 빈칸을 0 으로 채운 자료", None
    if in_box(lon, lat):
        return "정상", (lon, lat)
    if in_box(lat, lon):
        return "경도·위도가 뒤바뀜 → 바로잡음", (lat, lon)
    return "범위 밖", None

features, log = [], {}
rows = list(csv.DictReader(io.StringIO(CSV_TEXT)))   # 따옴표 안의 쉼표와 "" 를 csv 모듈이 풀어 준다
print("id  이름              진단")
for row in rows:
    why, xy = check(row)
    log[row["id"]] = why
    print(f"{row['id']:>2}  {row['name']:<14} {why}")
    if xy:                               # GeoJSON 의 좌표는 [경도, 위도] 순서 (RFC 7946)
        features.append({"type": "Feature",
                         "geometry": {"type": "Point", "coordinates": list(xy)},
                         "properties": {"id": int(row["id"]), "name": row["name"], "address": row["address"]}})

doc = {"type": "FeatureCollection", "features": features}
text = json.dumps(doc, ensure_ascii=False)
back = json.loads(text)
print(f"FeatureCollection: 피처 {len(features)}개, {len(text)}자, UTF-8 로 {len(text.encode('utf-8'))}바이트")
print("  첫 피처:", json.dumps(back["features"][0]["geometry"]), back["features"][2]["properties"]["name"])
assert back == doc and len(rows) == 6 and len(features) == 4
assert rows[0]["address"].endswith(", 1층") and rows[2]["name"] == '후보 F "터미널"'
assert log["7"].startswith("경도·위도가 뒤바뀜") and back["features"][3]["geometry"]["coordinates"] == [126.8254, 37.5603]

worst = 0.0                              # 소수 자릿수를 줄이면 점이 얼마나 움직이는가
for f in features:
    lon, lat = f["geometry"]["coordinates"]
    dx = (round(lon, DIGITS) - lon) * 111195 * math.cos(math.radians(lat))
    dy = (round(lat, DIGITS) - lat) * 111195
    worst = max(worst, math.hypot(dx, dy))
print(f"소수 {DIGITS}자리로 줄이면 최대 {worst:.1f} m 이동 (위도 0.001도는 약 111 m)")
assert worst < 0.001 * 111195

ring = [[0, 0], [0, 2], [3, 2], [3, 0], [0, 0]]      # 시계 방향으로 적힌 바깥 고리
signed = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:])) / 2
print(f"고리의 부호 있는 넓이 {signed}: 시계 방향 → 뒤집어 반시계로 {ring[::-1]}")
assert signed == -6 and ring[::-1][0] == ring[::-1][-1]
for field in ("branchname", "지점이름", "monthly_rent_manwon"):
    n = len(field.encode("utf-8"))
    print(f"  열 이름 {field}: {n}바이트 → 셰이프파일(DBF) 열 이름 10바이트 제한에 {'맞음' if n <= 10 else '걸림'}")
print("PASS CSV 6행을 진단해 4행을 GeoJSON 으로 왕복시켰다")
