# 15주차 · 특잇값 분해와 저랭크 근사
from math import sqrt

A = [[3, 0],
     [4, 5]]
IMAGE = [[4, 4, 1, 1],
         [4, 4, 1, 1],
         [1, 1, 2, 2],
         [1, 1, 2, 2]]                                  # 4x4 "그림"
ITERATIONS = 200

dot = lambda x, y: sum(a * b for a, b in zip(x, y))
frobenius = lambda M: sqrt(sum(x * x for row in M for x in row))
fmt = lambda v: "(" + ", ".join(f"{x:7.4f}" for x in v) + ")"

def top_singular(M):
    """M^T M 에 거듭제곱법을 써서 가장 큰 특잇값 σ 와 u, v 를 구한다."""
    MT = [list(c) for c in zip(*M)]
    v = [1 / (j + 1) for j in range(len(MT))]
    for _ in range(ITERATIONS):
        w = [dot(row, v) for row in M]                  # M v
        v = [dot(col, w) for col in MT]                 # M^T (M v)
        size = sqrt(dot(v, v))
        v = [x / size for x in v]
    w = [dot(row, v) for row in M]
    sigma = sqrt(dot(w, w))
    return sigma, [x / sigma for x in w], v

def svd(M, tol=1e-9):
    """σ u v^T 를 하나씩 떼어 내며 (디플레이션) 특잇값을 큰 것부터 구한다."""
    R, parts = [[float(x) for x in row] for row in M], []
    while len(parts) < min(len(M), len(M[0])) and frobenius(R) > tol:
        sigma, u, v = top_singular(R)
        parts.append((sigma, u, v))
        R = [[R[i][j] - sigma * u[i] * v[j] for j in range(len(v))] for i in range(len(u))]
    return parts

def approximate(parts, k, shape):
    return [[sum(s * u[i] * v[j] for s, u, v in parts[:k]) for j in range(shape[1])] for i in range(shape[0])]

parts = svd(A)
for k, (s, u, v) in enumerate(parts, 1):
    print(f"σ{k} = {s:.6f}, u{k} = {fmt(u)}, v{k} = {fmt(v)}")
assert abs(parts[0][0] - sqrt(45)) < 1e-9 and abs(parts[1][0] - sqrt(5)) < 1e-9
assert abs(parts[0][0] * parts[1][0] - 15) < 1e-9       # σ1·σ2 = |det A|
A1 = approximate(parts, 1, (2, 2))
error = frobenius([[A[i][j] - A1[i][j] for j in range(2)] for i in range(2)])
print(f"랭크 1 근사 A1 = {[[round(x, 4) for x in row] for row in A1]}, 오차 |A - A1| = {error:.6f}")
assert all(abs(A1[i][j] - [[1.5, 1.5], [4.5, 4.5]][i][j]) < 1e-9 for i in range(2) for j in range(2))
assert abs(error - sqrt(5)) < 1e-9

parts = svd(IMAGE)
print(f"그림의 특잇값: " + ", ".join(f"{s:.6f}" for s, _, _ in parts) + f"  (랭크 {len(parts)})")
assert len(parts) == 2 and abs(parts[0][0] - 2 * (3 + sqrt(2))) < 1e-9 and abs(parts[1][0] - 2 * (3 - sqrt(2))) < 1e-9
print("   k  저장할 수  오차(프로베니우스)  남은 특잇값으로 계산한 값")
for k in range(3):
    Ak = approximate(parts, k, (4, 4))
    error = frobenius([[IMAGE[i][j] - Ak[i][j] for j in range(4)] for i in range(4)])
    predicted = sqrt(sum(s * s for s, _, _ in parts[k:]))
    print(f"   {k} {k * (4 + 4 + 1):>8} {error:>16.6f} {predicted:>20.6f}")
    assert abs(error - predicted) < 1e-9                # 에카르트–영: 오차 = 버린 특잇값의 제곱합의 제곱근
print("   랭크 1 근사의 첫 행: " + fmt(approximate(parts, 1, (4, 4))[0]))
assert abs(sum(s * s for s, _, _ in parts) - frobenius(IMAGE) ** 2) < 1e-9
print("PASS A 의 특잇값 √45, √5, 랭크 1 오차 √5, 그림은 랭크 2 (특잇값 8.828, 3.172)")
