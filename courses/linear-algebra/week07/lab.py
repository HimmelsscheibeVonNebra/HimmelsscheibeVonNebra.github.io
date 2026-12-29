# 7주차 · 네 기본 부분공간 (그래프의 결합행렬)
from fractions import Fraction as F

EDGES = [(0, 1), (1, 2), (0, 2), (2, 3)]                # 간선 i -> j : 행에 -1(출발), +1(도착)
NODES = 4
B_LIST = [(1, 2, 3, 4), (1, 2, 4, 4)]                   # 간선마다 준 전위차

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

def nullspace(A):
    (R, pivots), out = rref(A), []
    for f in (j for j in range(len(A[0])) if j not in pivots):
        s = [F(0)] * len(A[0])
        s[f] = F(1)
        for i, p in enumerate(pivots):
            s[p] = -R[i][f]
        out.append(s)
    return out

dot = lambda x, y: sum(a * b for a, b in zip(x, y))
text = lambda v: "(" + ", ".join(str(x) for x in v) + ")"
A = [[-1 if k == i else 1 if k == j else 0 for k in range(NODES)] for i, j in EDGES]
AT = [list(c) for c in zip(*A)]
m, n = len(A), len(A[0])
R, pivots = rref(A)
r = len(pivots)
row_basis, col_basis = R[:r], [AT[p] for p in pivots]
null_basis, left_basis = nullspace(A), nullspace(AT)

print("결합행렬 A")
for (i, j), row in zip(EDGES, A):
    print(f"  간선 {i}->{j}  {row}")
print(f"m = {m}, n = {n}, 랭크 r = {r}")
print(f"  행공간   C(A^T) 차원 {len(row_basis)}: " + " ".join(text(v) for v in row_basis))
print(f"  열공간   C(A)   차원 {len(col_basis)}: " + " ".join(text(v) for v in col_basis))
print(f"  영공간   N(A)   차원 {len(null_basis)}: " + " ".join(text(v) for v in null_basis))
print(f"  좌영공간 N(A^T) 차원 {len(left_basis)}: " + " ".join(text(v) for v in left_basis))
assert (len(row_basis), len(col_basis), len(null_basis), len(left_basis)) == (r, r, n - r, m - r) == (3, 3, 1, 1)
assert null_basis == [[1, 1, 1, 1]] and left_basis == [[-1, -1, 1, 0]]
assert all(dot(x, v) == 0 for x in null_basis for v in A)           # 영공간 ⟂ 행공간
assert all(dot(y, c) == 0 for y in left_basis for c in AT)          # 좌영공간 ⟂ 열공간

for b in B_LIST:
    Rb, pb = rref([row + [c] for row, c in zip(A, b)])
    check = [str(dot(y, b)) for y in left_basis]       # 고리마다 전위차의 합
    if n in pb:
        print(f"b = {b}: y·b = {check} 에 0 이 아닌 값이 있으므로 해 없음")
        continue
    xp = [F(0)] * n
    for i, p in enumerate(pb):
        xp[p] = Rb[i][-1]
    print(f"b = {b}: y·b = {check}, 완전해 x = {text(xp)} + c·{text(null_basis[0])}")
    assert [dot(row, xp) for row in A] == list(b)
    assert [dot(row, [a + 5 * s for a, s in zip(xp, null_basis[0])]) for row in A] == list(b)
assert dot(left_basis[0], B_LIST[0]) == 0 and dot(left_basis[0], B_LIST[1]) == 1
print("PASS 차원 3, 3, 1, 1: 영공간은 상수 벡터, 좌영공간은 고리 하나, x = (-7,-6,-4,0) + c(1,1,1,1)")
