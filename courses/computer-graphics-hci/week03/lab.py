# 3주차 · 삼각형 채우기: 에지 함수와 무게중심 좌표
from fractions import Fraction

A, B, C = (1, 1), (10, 2), (4, 8)          # 삼각형 꼭짓점 (화소 좌표, y 는 아래로 증가)
VALUE = (0, 90, 30)                         # 꼭짓점마다 붙은 속성 (예: 밝기)
D = (12, 8)                                 # 변 BC 를 함께 쓰는 둘째 삼각형의 꼭짓점
W, H = 14, 10


def edge(a, b, p):                          # 벡터 ab 와 ap 의 2차원 외적
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def barycentric(a, b, c, p):                # (la, lb, lc), 합은 항상 1
    area2 = edge(a, b, c)                   # 삼각형 넓이의 2배 (부호 있음)
    return (Fraction(edge(b, c, p), area2), Fraction(edge(c, a, p), area2), Fraction(edge(a, b, p), area2))


def raster(a, b, c):                        # 경계 상자 안에서 세 좌표가 모두 0 이상인 화소
    xs = range(min(a[0], b[0], c[0]), max(a[0], b[0], c[0]) + 1)
    ys = range(min(a[1], b[1], c[1]), max(a[1], b[1], c[1]) + 1)
    inside = {(x, y) for y in ys for x in xs if min(barycentric(a, b, c, (x, y))) >= 0}
    return inside, len(xs) * len(ys)


area2 = edge(A, B, C)
print(f"에지 함수 E(A,B,C) = {area2}  -> 넓이 {Fraction(abs(area2), 2)}")
assert area2 == 60

print("점 P      la      lb      lc    보간값   판정")
for p in ((5, 3), (4, 8), (7, 5), (8, 5), (2, 5)):
    l = barycentric(A, B, C, p)
    value = sum(li * v for li, v in zip(l, VALUE))
    print(f"{str(p):8s}{str(l[0]):>6s}  {str(l[1]):>6s}  {str(l[2]):>6s}  {float(value):6.2f}   "
          + ("안" if min(l) >= 0 else "밖"))
    assert sum(l) == 1
assert barycentric(A, B, C, (5, 3)) == (Fraction(2, 5), Fraction(11, 30), Fraction(7, 30))
assert barycentric(A, B, C, C) == (0, 0, 1)
assert sum(li * v for li, v in zip(barycentric(A, B, C, (5, 3)), VALUE)) == 40

tri1, box = raster(A, B, C)
tri2, _ = raster(B, D, C)
for y in range(H):
    print("".join("X" if (x, y) in tri1 & tri2 else "1" if (x, y) in tri1 else "2" if (x, y) in tri2 else "."
                  for x in range(W)))
print(f"삼각형1 {len(tri1)}화소 (경계 상자 {box}화소 중), 삼각형2 {len(tri2)}화소, 두 번 칠한 화소 {sorted(tri1 & tri2)}")
assert len(tri1) == 35 and box == 80
assert tri1 & tri2 == {(10 - k, 2 + k) for k in range(7)}   # 공유 변 위의 격자점은 양쪽에서 모두 '안'
print("PASS 넓이 30, 무게중심 좌표의 합 1, 삼각형 35화소, 공유 변 중복 7화소")
