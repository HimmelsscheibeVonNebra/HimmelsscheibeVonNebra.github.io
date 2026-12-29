# 14주차 · 대칭 행렬과 스펙트럼 정리 (야코비 회전)
from fractions import Fraction as F
from math import atan2, cos, sin, sqrt

S = [[2, -1, 0],
     [-1, 2, -1],
     [0, -1, 2]]
INDEFINITE = [[1, 2],
              [2, 1]]
SWEEPS = 6

def matmul(P, Q):
    return [[sum(P[i][k] * Q[k][j] for k in range(len(Q))) for j in range(len(Q[0]))] for i in range(len(P))]

def transpose(P):
    return [list(c) for c in zip(*P)]

def off_norm(M):
    return sqrt(sum(M[i][j] ** 2 for i in range(len(M)) for j in range(len(M)) if i != j))

def jacobi(S, sweeps):
    """평면 회전 J 로 S <- J^T S J 를 되풀이해 대각선 밖 성분을 0 으로 보낸다."""
    n = len(S)
    M = [[float(x) for x in row] for row in S]
    Q = [[float(i == j) for j in range(n)] for i in range(n)]
    for sweep in range(1, sweeps + 1):
        for p in range(n):
            for q in range(p + 1, n):
                theta = 0.5 * atan2(2 * M[p][q], M[q][q] - M[p][p])
                J = [[float(i == j) for j in range(n)] for i in range(n)]
                J[p][p] = J[q][q] = cos(theta)
                J[p][q], J[q][p] = sin(theta), -sin(theta)
                M, Q = matmul(matmul(transpose(J), M), J), matmul(Q, J)
        print(f"   {sweep}번째 훑기: 대각선 밖 크기 {off_norm(M):.2e}, 대각 성분 "
              + ", ".join(f"{M[i][i]:.6f}" for i in range(n)))
    return [M[i][i] for i in range(n)], Q

def pivots(S):
    U = [[F(x) for x in row] for row in S]
    for k in range(len(U)):
        for i in range(k + 1, len(U)):
            U[i] = [a - U[i][k] / U[k][k] * b for a, b in zip(U[i], U[k])]
    return [U[k][k] for k in range(len(U))]

print("야코비 회전으로 S = Q Λ Q^T 구하기")
lam, Q = jacobi(S, SWEEPS)
QT, N = transpose(Q), range(len(S))
assert all(abs(sum(QT[i][k] * QT[j][k] for k in N) - (i == j)) < 1e-12 for i in N for j in N)   # Q^T Q = I
rebuilt = [[sum(lam[k] * Q[i][k] * Q[j][k] for k in N) for j in N] for i in N]
assert all(abs(rebuilt[i][j] - S[i][j]) < 1e-12 for i in N for j in N)                          # S = Σ λ q q^T
assert sorted(round(x, 9) for x in lam) == [round(x, 9) for x in (2 - sqrt(2), 2, 2 + sqrt(2))]
for value, q in sorted(zip(lam, QT)):
    print(f"   λ = {value:.6f}, q = (" + ", ".join(f"{x:7.4f}" for x in q) + ")")

p = pivots(S)
print(f"S 의 피벗 {[str(x) for x in p]} -> 모두 양수, 고윳값도 모두 양수: 양의 정부호")
assert p == [2, F(3, 2), F(4, 3)] and min(lam) > 0
for x in ((1, 0, 0), (1, 1, 1), (1, -1, 1), (1, 2, 3)):
    Sx = [sum(a * b for a, b in zip(row, x)) for row in S]
    energy, length = sum(a * b for a, b in zip(x, Sx)), sum(a * a for a in x)
    print(f"   x = {x}: x^T S x = {energy}, 레일리 몫 = {energy / length:.4f}")
    assert energy > 0 and min(lam) - 1e-9 <= energy / length <= max(lam) + 1e-9
p2 = pivots(INDEFINITE)
print(f"{INDEFINITE} 의 피벗 {[str(x) for x in p2]}, 고윳값 3, -1: 부정부호 (x = (1,-1) 에서 x^T S x = -2)")
assert p2 == [1, -3] and 1 * 1 + 2 * 2 * 1 * (-1) + 1 * 1 == -2
print("PASS S 의 고윳값 2-√2, 2, 2+√2, Q^T Q = I, S = QΛQ^T, 피벗 2, 3/2, 4/3 으로 양의 정부호")
