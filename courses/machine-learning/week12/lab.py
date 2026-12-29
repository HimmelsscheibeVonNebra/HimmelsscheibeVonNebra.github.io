# 12주차 · 주성분 분석: 2×2 공분산 행렬의 고윳값·고유벡터를 공식으로 구한다
import math

POINTS = [(1.0, 2.0), (2.0, 1.0), (3.0, 4.0), (4.0, 3.0), (5.0, 6.0), (6.0, 5.0)]
n = len(POINTS)

mx, my = sum(p[0] for p in POINTS) / n, sum(p[1] for p in POINTS) / n
centered = [(x - mx, y - my) for x, y in POINTS]          # 1) 평균을 뺀다
a = sum(x * x for x, _ in centered) / (n - 1)             # 2) 표본 공분산 C = [[a, b], [b, c]]
b = sum(x * y for x, y in centered) / (n - 1)
c = sum(y * y for _, y in centered) / (n - 1)
print(f"평균 ({mx}, {my}),  공분산 C = [[{a:.2f}, {b:.2f}], [{b:.2f}, {c:.2f}]]")

# 3) 고윳값: λ² − (a+c)λ + (ac − b²) = 0  ->  λ = (a+c)/2 ± √(((a−c)/2)² + b²)
half, root = (a + c) / 2, math.sqrt(((a - c) / 2) ** 2 + b * b)
lam1, lam2 = half + root, half - root


def unit_eigenvector(lam):           # (C − λI)v = 0 의 해 v ∝ (b, λ − a)  (b ≠ 0 일 때)
    vx, vy = (b, lam - a) if abs(b) > 1e-12 else ((1.0, 0.0) if abs(lam - a) < 1e-12 else (0.0, 1.0))
    size = math.hypot(vx, vy)
    return vx / size, vy / size


v1, v2 = unit_eigenvector(lam1), unit_eigenvector(lam2)
print(f"λ1 = {lam1:.2f}, v1 = ({v1[0]:.4f}, {v1[1]:.4f})")
print(f"λ2 = {lam2:.2f}, v2 = ({v2[0]:.4f}, {v2[1]:.4f})")
ratio = lam1 / (lam1 + lam2)
print(f"설명된 분산 비율: PC1 {ratio:.4f}, PC2 {1 - ratio:.4f}")

# 4) 사영: z = v·(x − 평균).  PC1 만 남기고 되돌리면 x̂ = 평균 + z1·v1
print("점          z1(PC1)  z2(PC2)   PC1 만으로 복원")
z1s, z2s, err = [], [], 0.0
for (x, y), (cx, cy) in zip(POINTS, centered):
    z1, z2 = cx * v1[0] + cy * v1[1], cx * v2[0] + cy * v2[1]
    rx, ry = mx + z1 * v1[0], my + z1 * v1[1]
    err += (x - rx) ** 2 + (y - ry) ** 2
    z1s.append(z1)
    z2s.append(z2)
    print(f"({x}, {y})  {z1:7.4f}  {z2:7.4f}   ({rx:.2f}, {ry:.2f})")
var1 = sum(z * z for z in z1s) / (n - 1)
var2 = sum(z * z for z in z2s) / (n - 1)
print(f"z1 의 분산 {var1:.2f}, z2 의 분산 {var2:.2f}, 복원 오차 제곱합 {err:.2f} = (n−1)·λ2")

close = lambda p, q: abs(p - q) < 1e-9
assert close(lam1, 6.4) and close(lam2, 0.6) and close(lam1 + lam2, a + c) and close(lam1 * lam2, a * c - b * b)
for lam, v in ((lam1, v1), (lam2, v2)):                   # C·v = λ·v
    assert close(a * v[0] + b * v[1], lam * v[0]) and close(b * v[0] + c * v[1], lam * v[1])
assert close(v1[0] * v2[0] + v1[1] * v2[1], 0) and close(var1, lam1) and close(var2, lam2)
assert close(sum(p * q for p, q in zip(z1s, z2s)), 0) and close(err, (n - 1) * lam2)
print(f"PASS λ1={lam1:.1f}, λ2={lam2:.1f}, 첫 주성분이 분산의 {ratio:.1%} 를 설명, 복원 오차 {err:.1f}")
