# 6주차 · 클리핑: 코언–서덜랜드 아웃코드와 서덜랜드–호지먼 다각형 클리핑
from fractions import Fraction as Fr

XMIN, XMAX, YMIN, YMAX = 0, 10, 0, 6                   # 클리핑 창
LEFT, RIGHT, BOTTOM, TOP = 1, 2, 4, 8                  # 아웃코드 비트
SEGMENTS = [((2, 1), (8, 5)), ((-3, 2), (-1, 5)), ((-2, 3), (4, 7)), ((-2, 5), (2, 9)), ((5, -2), (12, 5))]
POLYGON = [(2, 2), (14, 3), (6, 10)]                   # 창에 걸친 삼각형


def outcode(x, y):
    return (LEFT if x < XMIN else RIGHT if x > XMAX else 0) | (BOTTOM if y < YMIN else TOP if y > YMAX else 0)


def cohen_sutherland(p, q):
    (x0, y0), (x1, y1), steps = tuple(map(Fr, p)), tuple(map(Fr, q)), 0
    while True:
        c0, c1 = outcode(x0, y0), outcode(x1, y1)
        if not (c0 | c1):
            return ((x0, y0), (x1, y1)), steps         # 둘 다 안: 받아들인다
        if c0 & c1:
            return None, steps                         # 같은 바깥쪽: 버린다
        c = c0 or c1                                   # 바깥에 있는 끝점 하나를 경계로 옮긴다
        if c & TOP:
            x, y = x0 + (x1 - x0) * (YMAX - y0) / (y1 - y0), Fr(YMAX)
        elif c & BOTTOM:
            x, y = x0 + (x1 - x0) * (YMIN - y0) / (y1 - y0), Fr(YMIN)
        elif c & RIGHT:
            x, y = Fr(XMAX), y0 + (y1 - y0) * (XMAX - x0) / (x1 - x0)
        else:
            x, y = Fr(XMIN), y0 + (y1 - y0) * (XMIN - x0) / (x1 - x0)
        if c == c0:
            x0, y0 = x, y
        else:
            x1, y1 = x, y
        steps += 1

def clip_polygon(poly):                                # 경계 네 개로 차례로 자른다
    tests = [(lambda p: p[0] >= XMIN, 0, XMIN), (lambda p: p[0] <= XMAX, 0, XMAX),
             (lambda p: p[1] >= YMIN, 1, YMIN), (lambda p: p[1] <= YMAX, 1, YMAX)]
    for inside, axis, bound in tests:
        out = []                                       # 이번 경계로 자른 결과
        for i, cur in enumerate(poly):
            prev = poly[i - 1]
            if inside(cur) != inside(prev):            # 경계를 건너면 교점을 넣는다
                t = Fr(bound - prev[axis], cur[axis] - prev[axis])
                out.append(tuple(a + (b - a) * t for a, b in zip(prev, cur)))
            if inside(cur):
                out.append(cur)
        poly = out
    return poly


def fmt(p): return "(" + ", ".join(str(v) for v in p) + ")"

print("선분                 아웃코드     AND   결과")
results = []
for p, q in SEGMENTS:
    clipped, steps = cohen_sutherland(p, q)
    results.append(clipped)
    c0, c1 = outcode(*p), outcode(*q)
    text = "버림" if clipped is None else fmt(clipped[0]) + "-" + fmt(clipped[1])
    print(f"{str(p):9s}-{str(q):9s}  {c0:04b} {c1:04b}  {c0 & c1:04b}  {text}  (자르기 {steps}회)")
assert results[0] == ((2, 1), (8, 5)) and results[1] is None and results[3] is None
assert results[2] == ((0, Fr(13, 3)), (Fr(5, 2), 6)) and results[4] == ((7, 0), (10, 3))
assert outcode(-2, 5) & outcode(2, 9) == 0             # AND 가 0 이어도 창 밖일 수 있다

clipped = clip_polygon(POLYGON)
print("삼각형", POLYGON, "-> 꼭짓점", len(clipped), "개:", " ".join(fmt(p) for p in clipped))
assert clipped == [(4, 6), (2, 2), (10, Fr(8, 3)), (10, 6)] and all(XMIN <= x <= XMAX and YMIN <= y <= YMAX for x, y in clipped)
print("PASS 선분 5개 중 받아들임 1, 잘라 냄 2, 버림 2, 삼각형은 사각형이 된다")
