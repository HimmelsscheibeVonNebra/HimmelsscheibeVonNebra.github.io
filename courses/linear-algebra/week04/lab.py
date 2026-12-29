# 4주차 · 역행렬과 LU 분해
from fractions import Fraction as F

A = [[2, 4, -2], [4, 9, -3], [-2, -3, 7]]
RHS = [[2, 8, 10], [0, 1, 5]]                           # 같은 A 로 우변만 바꿔 푼다

def matmul(P, Q):
    return [[sum(P[i][k] * Q[k][j] for k in range(len(Q))) for j in range(len(Q[0]))] for i in range(len(P))]

def identity(n):
    return [[F(int(i == j)) for j in range(n)] for i in range(n)]

def show(name, P):
    print(name + "".join("\n   [" + " ".join(f"{str(x):>6}" for x in row) + "]" for row in P))

def inverse(A):
    """[A | I] 를 가우스–조르당 소거로 [I | A^-1] 로 바꾼다. 특이하면 None."""
    n = len(A)
    M = [[F(x) for x in row] + identity(n)[i] for i, row in enumerate(A)]
    for k in range(n):
        p = next((i for i in range(k, n) if M[i][k] != 0), None)
        if p is None:
            return None
        M[k], M[p] = M[p], M[k]
        M[k] = [x / M[k][k] for x in M[k]]
        for i in range(n):
            if i != k:
                M[i] = [a - M[i][k] * b for a, b in zip(M[i], M[k])]
    return [row[n:] for row in M]

def lu(A):
    """행 교환 없이 A = LU. L 의 대각선 아래에 승수를 적는다."""
    n = len(A)
    L, U = identity(n), [[F(x) for x in row] for row in A]
    for k in range(n):
        assert U[k][k] != 0, "피벗이 0 이면 행 교환이 필요하다 (PA = LU)"
        for i in range(k + 1, n):
            L[i][k] = U[i][k] / U[k][k]
            U[i] = [a - L[i][k] * b for a, b in zip(U[i], U[k])]
    return L, U

def lu_solve(L, U, b):
    n, c = len(b), [F(0)] * len(b)
    for i in range(n):                                  # Lc = b : 전진 대입
        c[i] = b[i] - sum(L[i][j] * c[j] for j in range(i))
    x = [F(0)] * n
    for i in range(n - 1, -1, -1):                      # Ux = c : 후진 대입
        x[i] = (c[i] - sum(U[i][j] * x[j] for j in range(i + 1, n))) / U[i][i]
    return c, x

L, U = lu(A)
show("L", L)
show("U", U)
assert L == [[1, 0, 0], [2, 1, 0], [-1, 1, 1]] and U == [[2, 4, -2], [0, 1, 1], [0, 0, 4]]
assert matmul(L, U) == A
for b in RHS:
    c, x = lu_solve(L, U, b)
    print(f"b = {b}: c = {[str(v) for v in c]}, x = {[str(v) for v in x]}")
    assert [sum(a * v for a, v in zip(row, x)) for row in A] == b
assert lu_solve(L, U, RHS[0]) == ([2, 4, 8], [-1, 2, 2])

Ainv = inverse(A)
show("A^-1", Ainv)
assert matmul(A, Ainv) == identity(3) == matmul(Ainv, A)
assert inverse([[2, 1], [5, 3]]) == [[3, -1], [-5, 2]]          # (1/(ad-bc))·[[d,-b],[-c,a]]
assert inverse([[1, 2], [2, 4]]) is None                        # 특이 행렬
P, Q = [[2, 1], [5, 3]], [[1, 2], [3, 4]]
assert inverse(matmul(P, Q)) == matmul(inverse(Q), inverse(P))  # (PQ)^-1 = Q^-1 P^-1
print(f"[[1,2],[2,4]] 의 역행렬: {inverse([[1, 2], [2, 4]])}")
print("PASS A = LU (승수 2, -1, 1), Lc=b 와 Ux=c 로 x=(-1,2,2), A·A^-1 = I")
