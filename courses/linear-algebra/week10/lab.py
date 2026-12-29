# 10주차 · 그람–슈미트와 QR 분해
from math import sqrt

A = [[1, 2, 3],
     [-1, 0, -3],
     [0, -2, 3]]                                        # 열 a, b, c 를 직교화한다
T, Y = [0, 1, 2, 3], [0, 4, 2, 4]                       # 9주차의 자료
EPS = 1e-8                                              # 거의 평행한 열을 만드는 작은 수

dot = lambda x, y: sum(a * b for a, b in zip(x, y))
columns = lambda M: [list(c) for c in zip(*M)]

def gram_schmidt(cols, modified=False):
    """열 목록을 정규직교 열 Q 와 상삼각 R 로 바꾼다 (A = QR)."""
    n = len(cols)
    Q, R = [], [[0.0] * n for _ in range(n)]
    for j, a in enumerate(cols):
        v = [float(x) for x in a]
        for i, q in enumerate(Q):
            R[i][j] = dot(q, v) if modified else dot(q, a)      # 수정판은 깎아 낸 벡터와 내적한다
            v = [x - R[i][j] * y for x, y in zip(v, q)]
        R[j][j] = sqrt(dot(v, v))
        Q.append([x / R[j][j] for x in v])
    return Q, R

def back_substitute(R, c):
    x = [0.0] * len(c)
    for i in range(len(c) - 1, -1, -1):
        x[i] = (c[i] - sum(R[i][j] * x[j] for j in range(i + 1, len(c)))) / R[i][i]
    return x

fmt = lambda v: "(" + ", ".join(f"{x:7.4f}" for x in v) + ")"
Q, R = gram_schmidt(columns(A))
for name, q in zip("123", Q):
    print(f"q{name} = {fmt(q)}")
print("R =")
for row in R:
    print("   " + fmt(row))
s2, s3, s6 = sqrt(2), sqrt(3), sqrt(6)
expected = [[s2, s2, sqrt(18)], [0, s6, -s6], [0, 0, s3]]
assert all(abs(R[i][j] - expected[i][j]) < 1e-12 for i in range(3) for j in range(3))
assert all(abs(dot(Q[i], Q[j]) - (i == j)) < 1e-12 for i in range(3) for j in range(3))     # Q^T Q = I
rebuilt = [[sum(Q[k][i] * R[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
assert all(abs(rebuilt[i][j] - A[i][j]) < 1e-12 for i in range(3) for j in range(3))        # QR = A

Q, R = gram_schmidt([[1] * len(T), T])
x = back_substitute(R, [dot(q, Y) for q in Q])          # R x = Q^T b
print(f"최소제곱을 QR 로: R = {[[round(v, 4) for v in row] for row in R]}, Q^T b = {fmt([dot(q, Y) for q in Q])}")
print(f"   x = {fmt(x)}")
assert abs(R[0][0] - 2) < 1e-12 and abs(R[0][1] - 3) < 1e-12 and abs(R[1][1] - sqrt(5)) < 1e-12
assert abs(x[0] - 1.0) < 1e-12 and abs(x[1] - 1.0) < 1e-12

print(f"거의 평행한 세 열 (eps = {EPS}) 에서 q2·q3")
near = [[1, EPS, 0, 0], [1, 0, EPS, 0], [1, 0, 0, EPS]]
loss = {}
for label, flag in (("고전", False), ("수정", True)):
    Q, _ = gram_schmidt(near, modified=flag)
    loss[label] = abs(dot(Q[1], Q[2]))
    print(f"   {label} 그람–슈미트: |q2·q3| = {loss[label]:.3e}")
assert loss["고전"] > 0.4 and loss["수정"] < 1e-6
print("PASS R 의 대각 성분 √2, √6, √3, QR 최소제곱 해 (1, 1), 수정 그람–슈미트가 직교성을 지킴")
