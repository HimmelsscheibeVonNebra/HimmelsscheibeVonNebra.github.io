# 16주차 · 기말 프로젝트 점검: 화면 하나를 그리고(래스터·깊이) 설계를 검사한다(Fitts·대비·SUS)
from math import log2

W, H = 40, 10                                          # 화면 (문자 칸). 한 칸을 16 화소로 본다.
CELL = 16
FITTS_A, FITTS_B = 0.2, 0.1                            # 가정한 예시 상수 (초, 초/비트)
START = (20, 5)                                        # 포인터가 출발하는 칸
# 위젯: (기호, x, y, 폭, 높이, 층 z(작을수록 앞), 글자색, 배경색)
DESIGN_A = [("S", 34, 0, 4, 1, 1, "#777777", "#FFFFFF"), ("C", 30, 0, 3, 1, 1, "#FFFFFF", "#0000FF"),
            ("D", 32, 0, 4, 2, 0, "#FF0000", "#FFFFFF")]
DESIGN_B = [("S", 15, 6, 10, 3, 1, "#FFFFFF", "#0000FF"), ("C", 27, 6, 8, 3, 1, "#000000", "#FFFFFF"),
            ("D", 2, 1, 6, 2, 1, "#FFFFFF", "#B00000")]
PILOT_SUS = {"A": [[3, 3, 3, 4, 3, 3, 2, 4, 3, 3], [2, 4, 3, 3, 3, 4, 3, 3, 2, 4]],
             "B": [[4, 2, 4, 2, 4, 1, 4, 2, 4, 2], [5, 2, 4, 1, 4, 2, 5, 2, 4, 2]]}   # 꾸며 낸 시범 응답


def render(design):                                    # 사각형 채우기 + 깊이 검사, 가려진 칸 수를 센다
    color, depth, hidden = [["."] * W for _ in range(H)], [[9] * W for _ in range(H)], {}
    for name, x, y, w, h, z, _, _ in design:
        for r in range(y, y + h):
            for c in range(x, x + w):
                if z < depth[r][c]:
                    if color[r][c] != ".":
                        hidden[color[r][c]] = hidden.get(color[r][c], 0) + 1
                    depth[r][c], color[r][c] = z, name
                else:
                    hidden[name] = hidden.get(name, 0) + 1
    return ["".join(row) for row in color], hidden


def luminance(hex_color):
    lin = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
           for c in (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def fitts(x, y, w, h):                                 # 중심까지의 거리, 폭은 짧은 변 (단순화)
    cx, cy = x + w / 2, y + h / 2
    d = ((cx - START[0]) ** 2 + (cy - START[1]) ** 2) ** 0.5 * CELL
    return FITTS_A + FITTS_B * log2(d / (min(w, h) * CELL) + 1)


def sus(a): return (sum(v - 1 for v in a[0::2]) + sum(5 - v for v in a[1::2])) * 2.5


report = {}
for label, design in (("A", DESIGN_A), ("B", DESIGN_B)):
    image, hidden = render(design)
    print(f"[설계 {label}]")
    print("\n".join(image))
    times = {d[0]: fitts(*d[1:5]) for d in design}
    ratios = {d[0]: contrast(d[6], d[7]) for d in design}
    score = sum(sus(r) for r in PILOT_SUS[label]) / len(PILOT_SUS[label])
    for name in times:
        print(f"  {name}: 이동 {times[name]:.3f}초, 대비 {ratios[name]:5.2f}:1 {'합격' if ratios[name] >= 4.5 else '불합격'}")
    print(f"  가려진 칸 {hidden}, 이동 시간 합 {sum(times.values()):.3f}초, SUS 평균 {score:.1f}")
    report[label] = (hidden, sum(times.values()), min(ratios.values()), score)
assert report["A"][0] == {"S": 2, "C": 1} and report["A"][2] < 4.5        # A: 겹침과 대비 문제
assert report["B"][0] == {} and report["B"][2] >= 4.5                    # B: 겹침 없음, 모두 AA
assert report["B"][1] < report["A"][1] and report["B"][3] > report["A"][3]
print(f"PASS 설계 B: 겹침 0, 최소 대비 {report['B'][2]:.2f}:1, 이동 {report['A'][1]:.3f} -> {report['B'][1]:.3f}초, SUS {report['A'][3]:.1f} -> {report['B'][3]:.1f}")
