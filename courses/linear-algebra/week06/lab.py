# 6주차 · 일차독립, 기저, 차원, 랭크
from fractions import Fraction as F

VECTORS = [(1, 2, 3), (4, 5, 6), (7, 8, 9), (1, 0, 0), (0, 1, 0)]
A = [[1, 2, 2, 2], [2, 4, 6, 8], [3, 6, 8, 10]]

def rref(A):
    M = [[F(x) for x in row] for row in A]
    pivots, r = [], 0
    for k in range(len(M[0])):
        p = next((i for i in range(r, len(M)) if M[i][k] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        M[r] = [x / M[r][k] for x in M[r]]
        for i in range(len(M)):
            if i != r:
                M[i] = [a - M[i][k] * b for a, b in zip(M[i], M[r])]
        pivots.append(k)
        r += 1
    return M, pivots

def rank(A):
    return len(rref(A)[1])

def transpose(A):
    return [list(c) for c in zip(*A)]

def coordinates(basis, v):
    """v = sum c_i·basis_i 인 계수. 기저 벡터를 열로 세운 연립방정식을 푼다."""
    R, pivots = rref(transpose(list(basis) + [v]))
    return [R[i][-1] for i in range(len(basis))]

print("벡터를 차례로 넣으며 기저 고르기")
basis = []
for v in VECTORS:
    before, after = len(basis), rank(transpose(basis + [v]))
    if after > before:
        basis.append(v)
        print(f"  {v}: 랭크 {before} -> {after}, 기저에 넣는다")
    else:
        c = coordinates(basis, v)
        text = " + ".join(f"({x})·{b}" for x, b in zip(c, basis))
        print(f"  {v}: 랭크 {before} 그대로, 종속 = {text}")
        assert tuple(sum(x * b[i] for x, b in zip(c, basis)) for i in range(len(v))) == v
print(f"기저 {basis}, 차원 {len(basis)}")
assert basis == [(1, 2, 3), (4, 5, 6), (1, 0, 0)]
assert coordinates(basis[:2], (7, 8, 9)) == [-1, 2]

R, pivots = rref(A)
print(f"A 의 랭크 {rank(A)}, A^T 의 랭크 {rank(transpose(A))}, 피벗 열 {[p + 1 for p in pivots]}")
assert rank(A) == rank(transpose(A)) == 2
col = lambda j: tuple(row[j] for row in A)
for j in (j for j in range(len(A[0])) if j not in pivots):      # 자유 열마다
    c = coordinates([col(p) for p in pivots], col(j))
    print(f"  열 {j + 1} = " + " + ".join(f"({x})·열 {p + 1}" for x, p in zip(c, pivots)))
assert coordinates([col(0), col(2)], col(3)) == [-2, 2]

u, v = (1, 2, 3), (1, 0, 2)
outer = [[a * b for b in v] for a in u]
print(f"u v^T = {outer}, 랭크 {rank(outer)}")
assert rank(outer) == 1
I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
product_rank = rank([[sum(outer[i][k] * I3[k][j] for k in range(3)) for j in range(3)] for i in range(3)])
assert product_rank <= min(rank(outer), rank(I3))       # rank(AB) <= min(rank A, rank B)
print("PASS (7,8,9) = -(1,2,3) + 2(4,5,6), R^3 의 기저 3개, rank A = rank A^T = 2, rank(u v^T) = 1")
