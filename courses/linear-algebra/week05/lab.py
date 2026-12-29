# 5주차 · 벡터 공간과 부분공간
from fractions import Fraction as F
from itertools import product

A = [[1, 2, 2, 2], [2, 4, 6, 8], [3, 6, 8, 10]]
B_LIST = [(1, 5, 6), (1, 5, 7)]                         # 열공간에 들어 있는지 물을 벡터
SETS = {                                                # R^2 의 부분집합 네 개
    "직선 y = 2x": lambda x, y: y == 2 * x,
    "직선 y = 2x + 1": lambda x, y: y == 2 * x + 1,
    "1사분면 x,y >= 0": lambda x, y: x >= 0 and y >= 0,
    "두 축 xy = 0": lambda x, y: x * y == 0,
}

def rref(A):
    """기약 행 사다리꼴 R 과 피벗 열 번호."""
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

def special_solutions(A):
    """자유변수 하나를 1, 나머지를 0 으로 둔 Ax = 0 의 해들."""
    (R, pivots), n, out = rref(A), len(A[0]), []
    for f in (j for j in range(n) if j not in pivots):
        s = [F(int(j == f)) for j in range(n)]
        for i, p in enumerate(pivots):
            s[p] = -R[i][f]
        out.append(s)
    return out

print("부분공간 판정 (격자점 -3..3 에서 검사)")
print(f"  {'집합':<18} 영벡터  덧셈  스칼라배")
grid, verdict = list(product(range(-3, 4), repeat=2)), {}
for name, inside in SETS.items():
    pts = [v for v in grid if inside(*v)]
    zero = inside(0, 0)
    add = all(inside(u[0] + v[0], u[1] + v[1]) for u in pts for v in pts)
    mul = all(inside(c * v[0], c * v[1]) for c in (-2, -1, 0, 3) for v in pts)
    verdict[name] = (zero, add, mul)
    print(f"  {name:<18} {'O' if zero else 'X':^6} {'O' if add else 'X':^5} {'O' if mul else 'X':^7}")
assert [all(v) for v in verdict.values()] == [True, False, False, False]

R, pivots = rref(A)
print("R = rref(A)")
for row in R:
    print("   [" + " ".join(f"{str(x):>3}" for x in row) + "]")
specials = special_solutions(A)
print(f"피벗 열 {[p + 1 for p in pivots]}, 자유 열 {[j + 1 for j in range(len(A[0])) if j not in pivots]}")
for s in specials:
    print(f"  특수해 {[str(v) for v in s]}")
    assert all(sum(a * v for a, v in zip(row, s)) == 0 for row in A)
assert pivots == [0, 2] and specials == [[-2, 1, 0, 0], [2, 0, -2, 1]]

member = []
for b in B_LIST:
    aug_pivots = rref([row + [c] for row, c in zip(A, b)])[1]
    member.append(len(A[0]) not in aug_pivots)          # 마지막 열이 피벗이면 0 = 1 꼴의 모순
    print(f"b = {b}: 열공간에 {'있다' if member[-1] else '없다'}")
assert member == [True, False]
print("PASS 부분공간은 y=2x 뿐, 특수해 (-2,1,0,0), (2,0,-2,1), (1,5,6) 만 열공간에 있음")
