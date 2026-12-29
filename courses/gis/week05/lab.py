# 5주차 · 점과 면의 관계를 내부·경계·외부로 가르고 DE-9IM 과 술어를 만든다
ZONE = [(0, 0), (8, 0), (8, 6), (0, 6)]              # 구역의 바깥 고리
HOLE = [(3, 2), (5, 2), (5, 4), (3, 4)]              # 구멍(호수)
POINTS = {"P1": (2, 3), "P2": (8, 3), "P3": (4, 3), "P4": (9, 9), "P5": (3, 3), "P6": (0, 0)}
RECTS = {"A": (0, 0, 4, 4), "B": (4, 0, 8, 4), "C": (4, 4, 6, 6), "D": (2, 2, 6, 6), "E": (1, 1, 2, 2), "F": (9, 9, 10, 10)}


def locate(pt, ring):                    # 광선 투사: 'I' 내부, 'B' 경계, 'E' 외부
    x, y = pt
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        cross = (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)
        if cross == 0 and min(x1, x2) <= x <= max(x1, x2) and min(y1, y2) <= y <= max(y1, y2):
            return "B"
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside          # 오른쪽으로 쏜 반직선이 변을 한 번 건넜다
    return "I" if inside else "E"


def locate_polygon(pt, shell, holes=()):
    where = locate(pt, shell)
    for hole in holes:
        inner = locate(pt, hole)
        if where == "I" and inner != "E":
            where = "B" if inner == "B" else "E"     # 구멍 안은 면의 외부, 구멍의 테두리는 면의 경계
    return where


def de9im(where):                        # ST_Relate(점, 면): 점의 내부·경계·외부 × 면의 내부·경계·외부
    row = {"I": "0FF", "B": "F0F", "E": "FF0"}[where]
    return row + "FFF" + "212"           # 점에는 경계가 없다. 면의 내부(2)·경계(1)는 점 밖에 남는다


print("점   위치  ST_Relate   Intersects Within Covers(면,점) Contains(면,점)")
table = {}
for name, pt in POINTS.items():
    w = locate_polygon(pt, ZONE, [HOLE])
    table[name] = (w, de9im(w))
    print(f"{name} {str(pt):<7} {w}  {de9im(w)}   {str(w != 'E'):<10} {str(w == 'I'):<6} {str(w != 'E'):<13} {w == 'I'}")
assert [table[k][0] for k in POINTS] == ["I", "B", "E", "E", "B", "B"]
assert table["P1"][1] == "0FFFFF212" and table["P2"][1] == "F0FFFF212" and table["P4"][1] == "FF0FFF212"


def relate_rect(a, b):                   # 축에 나란한 두 직사각형 (xmin, ymin, xmax, ymax)
    ox = min(a[2], b[2]) - max(a[0], b[0])           # x 축에서 겹친 길이 (음수면 떨어져 있다)
    oy = min(a[3], b[3]) - max(a[1], b[1])
    if ox < 0 or oy < 0:
        return "Disjoint"
    if ox == 0 or oy == 0:               # 내부끼리는 만나지 않고 경계만 닿는다
        return "Touches(선)" if ox > 0 or oy > 0 else "Touches(점)"
    if a[0] <= b[0] and a[1] <= b[1] and a[2] >= b[2] and a[3] >= b[3]:
        return "Contains"
    if b[0] <= a[0] and b[1] <= a[1] and b[2] >= a[2] and b[3] >= a[3]:
        return "Within"
    return "Overlaps"


pairs = [("A", "B"), ("A", "C"), ("A", "D"), ("A", "E"), ("E", "A"), ("A", "F")]
result = {p: relate_rect(RECTS[p[0]], RECTS[p[1]]) for p in pairs}
for (a, b), r in result.items():
    print(f"직사각형 {a}-{b}: {r:<12} Intersects={r != 'Disjoint'}")
assert list(result.values()) == ["Touches(선)", "Touches(점)", "Overlaps", "Contains", "Within", "Disjoint"]
print("PASS 점 6개의 위치와 DE-9IM, 직사각형 6쌍의 관계를 판정했다")
