# 16주차 · 응용 종합 (그래픽스 변환, 회귀, 주성분 분석)
from fractions import Fraction as F
from math import sqrt

SQUARE = [(1, 1), (2, 1), (2, 2), (1, 2)]               # 꼭짓점
CENTER = (1, 1)                                         # 회전 중심
POINTS = [(1, 1), (2, 3), (3, 2), (4, 4)]               # 회귀와 PCA 에 쓸 자료

def matmul(P, Q):
    return [[sum(P[i][k] * Q[k][j] for k in range(len(Q))) for j in range(len(Q[0]))] for i in range(len(P))]

def translate(tx, ty):
    return [[1, 0, tx], [0, 1, ty], [0, 0, 1]]

def scale(sx, sy):
    return [[sx, 0, 0], [0, sy, 0], [0, 0, 1]]

ROT90 = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]              # 반시계 90도 (cos = 0, sin = 1)

def apply(M, p):
    x, y, w = [sum(m * c for m, c in zip(row, (p[0], p[1], 1))) for row in M]
    return (x, y)

about = matmul(matmul(translate(*CENTER), ROT90), translate(-CENTER[0], -CENTER[1]))
print(f"점 {CENTER} 둘레의 90도 회전 = T·R·T^-1 = {about}")
print(f"   정사각형 {SQUARE} -> {[apply(about, p) for p in SQUARE]}")
assert about == [[0, -1, 2], [1, 0, 0], [0, 0, 1]] and apply(about, (2, 1)) == (1, 2) and apply(about, CENTER) == CENTER
TR, RT = matmul(translate(2, 0), ROT90), matmul(ROT90, translate(2, 0))
print(f"   (1,0) 에 회전 뒤 이동: {apply(TR, (1, 0))}, 이동 뒤 회전: {apply(RT, (1, 0))}")
assert apply(TR, (1, 0)) == (2, 1) and apply(RT, (1, 0)) == (0, 3)
stretched = [apply(scale(2, 3), p) for p in SQUARE]
area = lambda q: abs(sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4))) / 2
print(f"   확대 (2, 3): 넓이 {area(SQUARE):g} -> {area(stretched):g} (행렬식 6배)")
assert area(stretched) == 6 * area(SQUARE)

n = len(POINTS)
mx, my = F(sum(x for x, _ in POINTS), n), F(sum(y for _, y in POINTS), n)
D = [(x - mx, y - my) for x, y in POINTS]               # 평균을 뺀 자료
sxx, sxy, syy = (sum(a * b for a, b in zip(u, v)) / (n - 1) for u, v in
                 (([d[0] for d in D],) * 2, ([d[0] for d in D], [d[1] for d in D]), ([d[1] for d in D],) * 2))
print(f"평균 ({mx}, {my}), 공분산행렬 [[{sxx}, {sxy}], [{sxy}, {syy}]]")
slope = sxy / sxx
intercept = my - slope * mx
print(f"회귀직선 y = {intercept} + {slope}·x")
assert (sxx, sxy, syy) == (F(5, 3), F(4, 3), F(5, 3)) and (intercept, slope) == (F(1, 2), F(4, 5))

half, root = (sxx + syy) / 2, sqrt(float((sxx - syy) ** 2 / 4 + sxy ** 2))
l1, l2 = float(half) + root, float(half) - root         # 대칭 2x2 행렬의 두 고윳값
v = (float(sxy), l1 - float(sxx))
size = sqrt(v[0] ** 2 + v[1] ** 2)
pc1 = (v[0] / size, v[1] / size)
scores = [float(d[0]) * pc1[0] + float(d[1]) * pc1[1] for d in D]
print(f"고윳값 {l1:.4f}, {l2:.4f}: 제1주성분 ({pc1[0]:.4f}, {pc1[1]:.4f}), 설명 비율 {l1 / (l1 + l2):.2f}")
print("   주성분 점수 " + ", ".join(f"{s:.4f}" for s in scores))
assert abs(l1 - 3) < 1e-12 and abs(l2 - 1 / 3) < 1e-12 and abs(pc1[0] - pc1[1]) < 1e-12
assert abs(sum(s * s for s in scores) / (n - 1) - l1) < 1e-12       # 점수의 분산 = 가장 큰 고윳값
assert abs(pc1[1] / pc1[0] - 1) < 1e-12 and slope == F(4, 5)        # 주성분의 기울기 1, 회귀의 기울기 0.8
print("PASS 합성 변환 [[0,-1,2],[1,0,0],[0,0,1]], 회귀 y = 0.5 + 0.8x, 주성분 (1,1)/√2 가 분산의 90%")
