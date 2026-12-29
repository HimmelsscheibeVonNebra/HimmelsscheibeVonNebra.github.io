# 9주차 · 최소제곱
from fractions import Fraction as F

T = [0, 1, 2, 3]
Y = [0, 4, 2, 4]
RATE, STEPS = 0.1, 300                                  # 경사 하강법의 보폭과 반복 횟수

def solve(M, v):
    """정사각 연립방정식 Mx = v 를 분수로 푼다 (가우스–조르당)."""
    n = len(M)
    G = [[F(x) for x in row] + [F(c)] for row, c in zip(M, v)]
    for k in range(n):
        p = next(i for i in range(k, n) if G[i][k] != 0)
        G[k], G[p] = G[p], G[k]
        G[k] = [x / G[k][k] for x in G[k]]
        for i in range(n):
            if i != k:
                G[i] = [a - G[i][k] * b for a, b in zip(G[i], G[k])]
    return [row[-1] for row in G]

def least_squares(A, b):
    """정규방정식 A^T A x = A^T b 를 세워 푼다."""
    AT = [list(c) for c in zip(*A)]
    ATA = [[sum(p * q for p, q in zip(u, v)) for v in AT] for u in AT]
    ATb = [sum(p * q for p, q in zip(u, b)) for u in AT]
    x = solve(ATA, ATb)
    e = [bi - sum(a * c for a, c in zip(row, x)) for row, bi in zip(A, b)]
    return ATA, ATb, x, e

text = lambda v: "(" + ", ".join(str(x) for x in v) + ")"
models = {"상수 C": lambda t: [1], "직선 C + Dt": lambda t: [1, t], "포물선 C + Dt + Et^2": lambda t: [1, t, t * t]}
sse = {}
for name, columns in models.items():
    A = [columns(t) for t in T]
    ATA, ATb, x, e = least_squares(A, Y)
    sse[name] = sum(v * v for v in e)
    print(f"{name}: A^T A = {ATA}, A^T b = {ATb}")
    print(f"   계수 {text(x)}, 잔차 {text(e)}, 잔차 제곱합 {sse[name]}")
    assert all(sum(a * v for a, v in zip(col, e)) == 0 for col in zip(*A))     # A^T e = 0
    if name.startswith("직선"):
        line, line_e = x, e
assert line == [1, 1] and line_e == [-1, 2, -1, 0]
assert list(sse.values()) == [11, 6, 5]
r2 = 1 - sse["직선 C + Dt"] / sse["상수 C"]
print(f"직선의 결정계수 R^2 = 1 - {sse['직선 C + Dt']}/{sse['상수 C']} = {r2}")
assert r2 == F(5, 11)

print("경사 하강법으로 같은 직선 찾기: x <- x - rate·A^T(Ax - b)")
A = [[1.0, float(t)] for t in T]
x = [0.0, 0.0]
for step in range(1, STEPS + 1):
    r = [sum(a * c for a, c in zip(row, x)) - y for row, y in zip(A, Y)]
    grad = [sum(row[j] * ri for row, ri in zip(A, r)) for j in range(2)]
    x = [c - RATE * g for c, g in zip(x, grad)]
    if step in (1, 10, 50, 100, STEPS):
        print(f"   {step:>3}회: C = {x[0]:.6f}, D = {x[1]:.6f}, 잔차 제곱합 = {sum(v * v for v in r):.6f}")
assert abs(x[0] - 1.0) < 1e-9 and abs(x[1] - 1.0) < 1e-9
print("PASS 직선 1 + t (잔차 제곱합 6, R^2 = 5/11), 포물선은 5, 경사 하강법도 같은 해")
