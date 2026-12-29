# 8주차 · 직교성과 사영
from fractions import Fraction as F

LINE = (1, 1, 1)                                        # 직선의 방향 벡터 a
A = [[1, 0],
     [1, 1],
     [1, 2]]                                            # 열 두 개가 평면을 펼친다
B = (6, 0, 0)

def matmul(P, Q):
    return [[sum(P[i][k] * Q[k][j] for k in range(len(Q))) for j in range(len(Q[0]))] for i in range(len(P))]

def transpose(P):
    return [list(c) for c in zip(*P)]

def inverse2(M):
    (a, b), (c, d) = M
    det = F(a * d - b * c)
    return [[d / det, -b / det], [-c / det, a / det]]

def show(name, P):
    print(name)
    for row in P:
        print("   [" + " ".join(f"{str(x):>5}" for x in row) + "]")

dot = lambda x, y: sum(a * b for a, b in zip(x, y))
text = lambda v: "(" + ", ".join(str(x) for x in v) + ")"

xhat = F(dot(LINE, B), dot(LINE, LINE))
p = [xhat * a for a in LINE]
e = [b - q for b, q in zip(B, p)]
print(f"직선 위 사영: x = a·b / a·a = {xhat}, p = {text(p)}, e = {text(e)}, a·e = {dot(LINE, e)}")
assert p == [2, 2, 2] and e == [4, -2, -2] and dot(LINE, e) == 0

AT = transpose(A)
ATA = matmul(AT, A)
ATb = [dot(row, B) for row in AT]
x = [dot(row, ATb) for row in inverse2(ATA)]
p = [dot(row, x) for row in A]
e = [b - q for b, q in zip(B, p)]
print(f"A^T A = {ATA}, A^T b = {ATb}")
print(f"평면 위 사영: x = {text(x)}, p = {text(p)}, e = {text(e)}")
assert ATA == [[3, 3], [3, 5]] and x == [5, -3] and p == [5, 2, -1] and e == [1, -2, 1]
assert [dot(col, e) for col in AT] == [0, 0]            # 오차는 두 열과 모두 수직
print(f"|b|^2 = {dot(B, B)} = |p|^2 + |e|^2 = {dot(p, p)} + {dot(e, e)}")
assert dot(B, B) == dot(p, p) + dot(e, e) == 36

P = matmul(matmul(A, inverse2(ATA)), AT)
show("P = A (A^T A)^-1 A^T", P)
trace = sum(P[i][i] for i in range(3))
assert matmul(P, P) == P and transpose(P) == P and trace == 2          # P^2 = P, P^T = P, 대각합 = 랭크
I_minus_P = [[F(int(i == j)) - P[i][j] for j in range(3)] for i in range(3)]
assert [dot(row, B) for row in I_minus_P] == e          # I - P 는 직교여공간으로 사영한다
assert [dot(row, p) for row in P] == p                  # 이미 평면 위에 있으면 그대로
print(f"P 의 대각합 {trace}, (I-P)b = {text([dot(row, B) for row in I_minus_P])}")
print("PASS 직선 사영 (2,2,2), 평면 사영 (5,2,-1), 오차 (1,-2,1), P^2 = P = P^T")
