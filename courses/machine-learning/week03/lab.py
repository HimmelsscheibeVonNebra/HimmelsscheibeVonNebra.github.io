# 3주차 · 다항 특징과 규제: 특징 (x, x²) 에 릿지 회귀를 닫힌 해로 풀고 λ 를 바꿔 본다
TRAIN = [(-2.0, -2.6), (-1.0, -1.6), (0.0, 1.9), (1.0, 2.4), (2.0, 5.9)]      # y ≈ 1 + 2x + 잡음
VAL = [(-1.5, -2.1), (-0.5, 0.2), (0.5, 1.8), (1.5, 4.2), (3.0, 6.8)]
LAMBDAS = [0.0, 0.1, 1.0, 10.0, 100.0]


def features(x):                     # 다항 특징: 입력 하나를 (x, x²) 두 개로 늘린다
    return (x, x * x)


def ridge_fit(rows, lam):
    """평균을 뺀 특징에서 (XᵀX + λI) w = Xᵀy 를 2×2 로 푼다. 절편은 벌점을 주지 않는다."""
    n = len(rows)
    F = [features(x) for x, _ in rows]
    m1, m2 = sum(f[0] for f in F) / n, sum(f[1] for f in F) / n
    my = sum(y for _, y in rows) / n
    a11 = sum((f[0] - m1) ** 2 for f in F) + lam
    a22 = sum((f[1] - m2) ** 2 for f in F) + lam
    a12 = sum((f[0] - m1) * (f[1] - m2) for f in F)
    c1 = sum((f[0] - m1) * (y - my) for f, (_, y) in zip(F, rows))
    c2 = sum((f[1] - m2) * (y - my) for f, (_, y) in zip(F, rows))
    det = a11 * a22 - a12 * a12
    w1, w2 = (a22 * c1 - a12 * c2) / det, (a11 * c2 - a12 * c1) / det
    return w1, w2, my - w1 * m1 - w2 * m2


def mse(model, rows):
    w1, w2, b = model
    return sum((w1 * x + w2 * x * x + b - y) ** 2 for x, y in rows) / len(rows)


print("    λ       w1       w2        b   w1²+w2²  학습 MSE  검증 MSE")
table = []
for lam in LAMBDAS:
    w1, w2, b = model = ridge_fit(TRAIN, lam)
    table.append((lam, w1 * w1 + w2 * w2, mse(model, TRAIN), mse(model, VAL)))
    print(f"{lam:6.1f} {w1:8.4f} {w2:8.4f} {b:8.4f} {table[-1][1]:9.4f} {table[-1][2]:9.4f} {table[-1][3]:9.4f}")
best = min(table, key=lambda r: r[3])
print(f"검증 MSE 가 가장 작은 λ = {best[0]}")


def soft(z, lam):                    # 라쏘의 연한 임계값 함수 S(z, λ)
    return (z - lam if z > lam else z + lam if z < -lam else 0.0)


# 특징이 하나일 때 라쏘 (1/2)Σ(y − w·x)² + λ|w| 의 해는 w = S(Σxy, λ) / Σx²
sxy = sum(x * y for x, y in TRAIN)
sxx = sum(x * x for x, _ in TRAIN)
print(f"특징 하나의 라쏘: Σxy={sxy:.1f}, Σx²={sxx:.1f}")
for lam in (0.0, 5.0, 25.0):
    w = soft(sxy, lam) / sxx
    grid = min((k / 1000 for k in range(-3000, 3001)),
               key=lambda v: 0.5 * sum((y - v * x) ** 2 for x, y in TRAIN) + lam * abs(v))
    print(f"  λ={lam:5.1f}  공식 w={w:.3f}  격자 탐색 w={grid:.3f}")
    assert abs(w - grid) < 1e-9

norms, train_mse = [r[1] for r in table], [r[2] for r in table]
assert norms == sorted(norms, reverse=True)               # λ 가 커지면 가중치가 줄어든다
assert train_mse == sorted(train_mse)                     # 학습 오차는 늘기만 한다
assert 0 < best[0] < 100                                  # 검증 오차는 중간 λ 에서 가장 작다
print(f"PASS λ={best[0]} 에서 검증 MSE {best[3]:.4f} (λ=0 일 때 {table[0][3]:.4f}), λ=25 라쏘는 w=0")
