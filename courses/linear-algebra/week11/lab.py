# 11주차 · 행렬식
from fractions import Fraction as F
from itertools import permutations

A = [[2, 4, -2],
     [4, 9, -3],
     [-2, -3, 7]]
B = [2, 8, 10]
TRIANGLE = [(0, 0), (4, 0), (1, 3)]

def sign(perm):
    """순열의 부호: 자리바꿈(역전) 수가 짝수면 +1, 홀수면 -1."""
    inversions = sum(1 for i in range(len(perm)) for j in range(i + 1, len(perm)) if perm[i] > perm[j])
    return -1 if inversions % 2 else 1

def det_permutation(M, trace=False):
    total = 0
    for perm in permutations(range(len(M))):
        term = sign(perm)
        for i, j in enumerate(perm):
            term *= M[i][j]
        if trace:
            print(f"   열 순서 {tuple(j + 1 for j in perm)}  부호 {sign(perm):+d}  항 {term:+d}")
        total += term
    return total

def det_cofactor(M):
    if len(M) == 1:
        return M[0][0]
    return sum((-1) ** j * M[0][j] * det_cofactor([row[:j] + row[j + 1:] for row in M[1:]]) for j in range(len(M)))

def det_elimination(M):
    """소거로 삼각행렬을 만든다. 행렬식 = (행 교환 부호) x (피벗의 곱)."""
    U, d = [[F(x) for x in row] for row in M], F(1)
    for k in range(len(U)):
        p = next((i for i in range(k, len(U)) if U[i][k] != 0), None)
        if p is None:
            return F(0)
        if p != k:
            U[k], U[p], d = U[p], U[k], -d
        d *= U[k][k]
        for i in range(k + 1, len(U)):
            U[i] = [a - U[i][k] / U[k][k] * b for a, b in zip(U[i], U[k])]
    return d

print("순열 공식의 여섯 항")
d = det_permutation(A, trace=True)
print(f"det A: 순열 공식 {d}, 여인수 전개 {det_cofactor(A)}, 소거(피벗의 곱) {det_elimination(A)}")
assert d == det_cofactor(A) == det_elimination(A) == 8

AT = [list(c) for c in zip(*A)]
C = [[1, 2, 0], [0, 1, 3], [1, 0, 1]]
AC = [[sum(A[i][k] * C[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
print(f"det C = {det_cofactor(C)}, det(AC) = {det_cofactor(AC)}, det(2A) = {det_cofactor([[2 * x for x in r] for r in A])}")
assert det_cofactor(AT) == 8 and det_cofactor(AC) == 8 * det_cofactor(C) == 56
assert det_cofactor([[2 * x for x in r] for r in A]) == 2 ** 3 * 8
assert det_elimination([[0, 2], [3, 1]]) == -6 and det_elimination([[1, 2], [2, 4]]) == 0

x = []
for j in range(3):                                      # 크라메르 공식: j 열을 b 로 바꾼다
    Bj = [row[:j] + [bi] + row[j + 1:] for row, bi in zip(A, B)]
    x.append(F(det_cofactor(Bj), d))
    print(f"   det B{j + 1} = {det_cofactor(Bj)},  x{j + 1} = {x[-1]}")
assert x == [-1, 2, 2]

(x0, y0), (x1, y1), (x2, y2) = TRIANGLE
area = F(abs(det_cofactor([[x1 - x0, y1 - y0], [x2 - x0, y2 - y0]])), 2)
print(f"삼각형 {TRIANGLE} 의 넓이 = |det| / 2 = {area}")
assert area == 6
print("PASS det A = 8 (세 방법 일치), det(AC) = 56, det(2A) = 64, 크라메르 해 (-1,2,2), 넓이 6")
