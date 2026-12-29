# 15주차 · 프로젝트 뼈대: 신규 지점 후보를 제약으로 거르고, 기준을 정규화해 가중 점수와 민감도를 본다
import math

R = 6371008.8
BRANCH = [(126.9769, 37.5708), (127.0276, 37.4979), (126.9398, 37.5551), (126.9238, 37.5575),
          (127.0700, 37.5403), (127.1008, 37.5133), (126.9245, 37.5219), (126.9840, 37.5636),
          (127.0160, 37.5925), (126.8890, 37.5050), (127.1278, 37.5390), (127.0260, 37.6380)]
CANDIDATES = [                           # (이름, 경도, 위도, 월 임대료 만원) — 가상의 후보
    ("A 왕십리", 127.0370, 37.5612, 420), ("B 노원", 127.0617, 37.6543, 310), ("C 사당", 126.9816, 37.4766, 380),
    ("D 목동", 126.8750, 37.5263, 350), ("E 연신내", 126.9210, 37.6190, 290), ("F 터미널", 127.0045, 37.5049, 520),
    ("G 마곡", 126.8254, 37.5603, 300), ("I 상봉", 127.0857, 37.5966, 270), ("J 서울대입구", 126.9527, 37.4812, 330),
    ("L 용산", 126.9648, 37.5299, 480),
]
MIN_SEP, CAP = 3000, 9000                # 제약: 기존 지점에서 3 km 이상. 거리 점수는 9 km 에서 자른다
WEIGHTS = {"기본": (0.5, 0.5), "거리 중시": (0.8, 0.2), "임대료 중시": (0.2, 0.8)}   # (거리, 임대료)


def meters(lon1, lat1, lon2, lat2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


# 1. 기준 재기: 가장 가까운 기존 지점까지의 거리 (자기 잠식을 피하는 정도)
measured = [(name, min(meters(lon, lat, bx, by) for bx, by in BRANCH), rent) for name, lon, lat, rent in CANDIDATES]
# 2. 제약으로 거르기
passed = [m for m in measured if m[1] >= MIN_SEP]
dropped = [m[0] for m in measured if m[1] < MIN_SEP]
print(f"후보 {len(measured)}곳 가운데 {MIN_SEP} m 제약 탈락 {len(dropped)}곳: {dropped}")

# 3. 정규화: 기준마다 0~1 로 맞춘다. 거리는 클수록, 임대료는 작을수록 좋다
rents = [m[2] for m in passed]
norm = {name: (min(sep, CAP) / CAP, (max(rents) - rent) / (max(rents) - min(rents))) for name, sep, rent in passed}
print("후보          거리(m)  임대료  거리 점수  임대료 점수")
for name, sep, rent in passed:
    print(f"{name:<10} {sep:>8.0f} {rent:>6} {norm[name][0]:>9.3f} {norm[name][1]:>10.3f}")

# 4. 가중 합과 5. 민감도: 가중치를 바꿔도 1위가 그대로인가
winners = {}
for label, (w_sep, w_rent) in WEIGHTS.items():
    ranking = sorted(norm, key=lambda n: -(w_sep * norm[n][0] + w_rent * norm[n][1]))
    top = [(n, round(w_sep * norm[n][0] + w_rent * norm[n][1], 3)) for n in ranking[:3]]
    winners[label] = ranking[0]
    print(f"가중치 {label}{(w_sep, w_rent)}: {top}")

assert len(passed) + len(dropped) == len(CANDIDATES) and dropped == ["D 목동", "F 터미널"]
assert all(0 <= v <= 1 for pair in norm.values() for v in pair)
stable = len(set(winners.values())) == 1
print("1위:", winners, "→", "가중치에 흔들리지 않는다" if stable else "가중치에 따라 바뀐다")
assert winners["기본"] == "G 마곡" and winners["임대료 중시"] == "I 상봉" and not stable
print(f"PASS 후보 {len(passed)}곳에 점수를 매기고 가중치 3가지로 1위를 견주었다")
