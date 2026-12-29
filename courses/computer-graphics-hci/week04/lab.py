# 4주차 · 2D·3D 변환과 동차좌표: 3x3, 4x4 행렬을 손으로 곱한다
from math import cos, sin, radians, isclose

SHAPE = [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2)]      # 2차원 L 자 모양의 점들
MOVE = (5, 1)                                         # 회전 뒤의 이동량
ANGLE = 90                                            # 회전각(도)


def matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def apply(m, v):                                      # 행렬 x 열벡터
    return tuple(sum(r * x for r, x in zip(row, v)) for row in m)


def cs(deg):                                          # 90도의 배수는 정수로 정확히
    exact = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}
    return exact.get(deg % 360, (cos(radians(deg)), sin(radians(deg))))


def t2(tx, ty): return [[1, 0, tx], [0, 1, ty], [0, 0, 1]]
def s2(sx, sy): return [[sx, 0, 0], [0, sy, 0], [0, 0, 1]]
def r2(deg): c, s = cs(deg); return [[c, -s, 0], [s, c, 0], [0, 0, 1]]
def t3(x, y, z): return [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1]]
def rx(deg): c, s = cs(deg); return [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]]
def ry(deg): c, s = cs(deg); return [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]]
def transpose(m): return [list(r) for r in zip(*m)]


# (1) 2차원: 회전한 뒤 이동 M = T·R  (오른쪽 행렬이 먼저 적용된다)
m = matmul(t2(*MOVE), r2(ANGLE))
moved = [apply(m, (x, y, 1))[:2] for x, y in SHAPE]
print("M = T(5,1)·R(90) =", m)
print("L 자 모양:", SHAPE, "->", moved)
for y in range(3, -1, -1):                            # y 는 위로 증가
    print("".join("o" if (x, y) in SHAPE else "#" if (x, y) in moved else "." for x in range(7)))
assert m == [[0, -1, 5], [1, 0, 1], [0, 0, 1]] and moved == [(5, 1), (5, 2), (5, 3), (4, 1), (3, 1)]
a = apply(matmul(t2(3, 0), s2(2, 2)), (1, 1, 1))      # 확대 뒤 이동
b = apply(matmul(s2(2, 2), t2(3, 0)), (1, 1, 1))      # 이동 뒤 확대
print("점 (1,1): 확대 뒤 이동", a[:2], " 이동 뒤 확대", b[:2])
assert a == (5, 2, 1) and b == (8, 2, 1)

# (2) 3차원: 모델 행렬 M = T(2,0,0)·Ry(90), 점(w=1)과 방향(w=0)
m3 = matmul(t3(2, 0, 0), ry(90))
print("M = T(2,0,0)·Ry(90):")
for row in m3:
    print("   ", row)
point, vector = apply(m3, (1, 0, 0, 1)), apply(m3, (1, 0, 0, 0))
print("점 (1,0,0,1) ->", point, "  방향 (1,0,0,0) ->", vector)
assert point == (2, 0, -1, 1) and vector == (0, 0, -1, 0)   # 방향은 이동의 영향을 받지 않는다
inv = matmul(transpose(ry(90)), t3(-2, 0, 0))               # 강체 변환의 역: R^T · T(-t)
assert matmul(m3, inv) == t3(0, 0, 0)
p1 = apply(matmul(rx(90), ry(90)), (0, 0, 1, 1))            # Ry 먼저, 그다음 Rx
p2 = apply(matmul(ry(90), rx(90)), (0, 0, 1, 1))            # Rx 먼저, 그다음 Ry
print("(0,0,1): Rx·Ry ->", p1[:3], "  Ry·Rx ->", p2[:3])
assert p1 == (1, 0, 0, 1) and p2 == (0, -1, 0, 1)

# (3) 임의의 각: 회전은 길이를 보존한다
q = apply(ry(30), (1, 2, 3, 1))
print("Ry(30)·(1,2,3) =", tuple(round(v, 4) for v in q[:3]))
assert isclose(sum(v * v for v in q[:3]), 14) and isclose(q[0], cos(radians(30)) + 3 * 0.5)
print("PASS 2D 합성 T·R, 변환 순서, 4x4 모델 행렬, 점과 방향, 강체 변환의 역")
