# 12주차 · 고윳값과 고유벡터
import cmath
from math import sqrt

EXAMPLES = {
    "A": [[4, 1], [2, 3]],
    "회전 90도": [[0, -1], [1, 0]],
    "사영": [[0.5, 0.5], [0.5, 0.5]],
    "층밀림": [[2, 1], [0, 2]],
}
S = [[2, -1, 0],
     [-1, 2, -1],
     [0, -1, 2]]

def eig2(M):
    """2x2: 특성방정식 λ^2 - (대각합)λ + (행렬식) = 0 의 두 근."""
    (a, b), (c, d) = M
    trace, det = a + d, a * d - b * c
    root = cmath.sqrt(trace * trace - 4 * det)
    return (trace + root) / 2, (trace - root) / 2

def eigenvector(M, lam):
    """(M - λI)x = 0 의 해 하나."""
    (a, b), (c, d) = M
    v = (b, lam - a) if abs(b) + abs(lam - a) > 1e-12 else (lam - d, c)
    return v if abs(v[0]) + abs(v[1]) > 1e-12 else (1, 0)

def tidy(z):
    z = complex(z)
    if abs(z.imag) < 1e-12:
        return f"{z.real:g}"
    return f"{z.imag:g}i" if abs(z.real) < 1e-12 else f"{z.real:g}{z.imag:+g}i"

def det3(M, lam=0.0):
    (a, b, c), (d, e, f), (g, h, i) = [[M[r][k] - lam * (r == k) for k in range(3)] for r in range(3)]
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)

print(f"{'행렬':<8} {'대각합':>5} {'행렬식':>5}   고윳값        고유벡터")
for name, M in EXAMPLES.items():
    l1, l2 = eig2(M)
    v1, v2 = eigenvector(M, l1), eigenvector(M, l2)
    trace, det = M[0][0] + M[1][1], M[0][0] * M[1][1] - M[0][1] * M[1][0]
    print(f"{name:<8} {trace:>7g} {det:>7g}   {tidy(l1):>4}, {tidy(l2):<6}  "
          f"({tidy(v1[0])}, {tidy(v1[1])}), ({tidy(v2[0])}, {tidy(v2[1])})")
    assert abs(l1 + l2 - trace) < 1e-12 and abs(l1 * l2 - det) < 1e-12      # 합 = 대각합, 곱 = 행렬식
    for lam, v in ((l1, v1), (l2, v2)):
        assert all(abs(M[i][0] * v[0] + M[i][1] * v[1] - lam * v[i]) < 1e-12 for i in range(2))    # Mx = λx
A = EXAMPLES["A"]
assert eig2(A) == (5, 2) and eigenvector(A, 5) == (1, 1) and eigenvector(A, 2) == (1, -2)
assert eig2(EXAMPLES["회전 90도"]) == (1j, -1j) and eig2(EXAMPLES["층밀림"]) == (2, 2)

A2 = [[sum(A[i][k] * A[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
A3I = [[A[i][j] + 3 * (i == j) for j in range(2)] for i in range(2)]
print(f"A^2 의 고윳값 {[tidy(z) for z in eig2(A2)]}, A + 3I 의 고윳값 {[tidy(z) for z in eig2(A3I)]}")
assert eig2(A2) == (25, 4) and eig2(A3I) == (8, 5)

print("3x3 행렬 S: p(λ) = det(S - λI) 의 부호가 바뀌는 구간을 이분법으로 좁힌다")
print("   λ    " + "  ".join(f"{k:>5}" for k in range(5)))
print("   p(λ) " + "  ".join(f"{det3(S, k):>5g}" for k in range(5)))
roots = []
for lo, hi in ((0, 1), (1.5, 2.5), (3, 4)):
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if det3(S, lo) * det3(S, mid) > 0 else (lo, mid)
    roots.append((lo + hi) / 2)
print("   고윳값 " + ", ".join(f"{r:.6f}" for r in roots))
assert all(abs(r - t) < 1e-9 for r, t in zip(roots, (2 - sqrt(2), 2, 2 + sqrt(2))))
assert abs(sum(roots) - 6) < 1e-9 and abs(roots[0] * roots[1] * roots[2] - det3(S)) < 1e-9
print("PASS A 의 고윳값 5, 2 (고유벡터 (1,1), (1,-2)), 회전은 ±i, S 의 고윳값 2-√2, 2, 2+√2")
