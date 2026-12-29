# 2주차 · 연립일차방정식과 가우스 소거
from fractions import Fraction as F

A = [[2, 4, -2],
     [4, 9, -3],
     [-2, -3, 7]]
B = [2, 8, 10]

def show(M):
    for row in M:
        print("    [" + " ".join(f"{str(x):>4}" for x in row[:-1]) + f" | {str(row[-1]):>4}]")

def solve(A, b, trace=False):
    """첨가행렬을 소거한다. (상태, 해, 피벗 목록)을 돌려준다."""
    n = len(A)
    M = [[F(x) for x in row] + [F(c)] for row, c in zip(A, b)]
    pivots, r = [], 0
    for k in range(n):
        p = next((i for i in range(r, n) if M[i][k] != 0), None)
        if p is None:
            continue                                    # 이 열에는 피벗이 없다
        if p != r:
            M[r], M[p] = M[p], M[r]
            if trace:
                print(f"  행 {r + 1} <-> 행 {p + 1}")
        for i in range(r + 1, n):
            m = M[i][k] / M[r][k]                       # 승수
            if m != 0:
                M[i] = [a - m * c for a, c in zip(M[i], M[r])]
                if trace:
                    print(f"  행 {i + 1} - ({m})·행 {r + 1}")
        pivots.append(M[r][k])
        r += 1
    if trace:
        show(M)
    if any(all(x == 0 for x in row[:-1]) and row[-1] != 0 for row in M):
        return "해 없음", None, pivots
    if r < n:
        return "해가 무수히 많음", None, pivots
    x = [F(0)] * n
    for i in range(n - 1, -1, -1):                      # 후진 대입
        x[i] = (M[i][-1] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return "유일한 해", x, pivots

print("소거 과정")
state, x, pivots = solve(A, B, trace=True)
print(f"{state}: x = {x and [str(v) for v in x]}, 피벗 = {[str(p) for p in pivots]}")
assert x == [-1, 2, 2] and pivots == [2, 1, 4]
assert all(sum(a * v for a, v in zip(row, x)) == c for row, c in zip(A, B))    # 대입 검산

print("행 교환이 필요한 경우")
state, x, pivots = solve([[0, 2], [3, 1]], [4, 5], trace=True)
print(f"{state}: x = {[str(v) for v in x]}")
assert x == [1, 2] and pivots == [3, 2]

print("피벗이 모자란 경우")
for rhs in ([3, 6], [3, 7]):
    state, x, pivots = solve([[1, 2], [2, 4]], rhs)
    print(f"  x+2y={rhs[0]}, 2x+4y={rhs[1]}: {state} (피벗 {len(pivots)}개)")
assert solve([[1, 2], [2, 4]], [3, 6])[0] == "해가 무수히 많음"
assert solve([[1, 2], [2, 4]], [3, 7])[0] == "해 없음"
print("PASS 피벗 2, 1, 4 로 x=(-1, 2, 2), 행 교환 뒤 (1, 2), 특이한 경우 두 가지 구별")
