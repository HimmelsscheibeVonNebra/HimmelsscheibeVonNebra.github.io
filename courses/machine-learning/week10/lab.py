# 10주차 · 서포트 벡터 머신: 마진, 힌지 손실의 부분경사 하강, 커널 계산
import math

POS = [(3.0, 3.0), (4.0, 3.0), (3.0, 5.0), (5.0, 2.0)]    # y = +1
NEG = [(1.0, 1.0), (0.0, 1.0), (1.0, 0.0), (0.0, 0.0), (-1.0, 2.0)]   # y = −1
DATA = [(p, 1) for p in POS] + [(p, -1) for p in NEG]
LAM, STEPS = 0.01, 20000
n = len(DATA)


def f(w, b, x):
    return w[0] * x[0] + w[1] * x[1] + b


def objective(w, b):                 # J = (λ/2)·‖w‖² + (1/n) Σ max(0, 1 − y·(w·x + b))
    return LAM / 2 * (w[0] ** 2 + w[1] ** 2) + sum(max(0.0, 1 - y * f(w, b, x)) for x, y in DATA) / n


# 1) 손으로 구한 최대 마진 해: 가장 가까운 두 점 (1,1) 과 (3,3) 이 서포트 벡터
w_star, b_star = (0.5, 0.5), -2.0
print("점           y   y·(w·x+b)   초평면까지 거리")
norm = math.hypot(*w_star)
for x, y in DATA:
    m = y * f(w_star, b_star, x)
    print(f"{str(x):<12} {y:+d} {m:8.2f} {m / norm:12.3f}" + ("   <- 서포트 벡터" if abs(m - 1) < 1e-9 else ""))
margins = [y * f(w_star, b_star, x) for x, y in DATA]
print(f"‖w‖ = {norm:.4f}, 마진 폭 2/‖w‖ = {2 / norm:.4f}")

# 2) 부분경사 하강: 마진이 1 보다 작은 점만 기울기에 −y·x 를 보탠다
w, b = [0.0, 0.0], 0.0
print("  반복     w1      w2       b      목적함수")
for t in range(1, STEPS + 1):
    eta = 1 / (1 + 0.01 * t)                              # 점점 줄어드는 학습률
    gw, gb = [LAM * w[0], LAM * w[1]], 0.0
    for x, y in DATA:
        if y * f(w, b, x) < 1:
            gw[0] -= y * x[0] / n
            gw[1] -= y * x[1] / n
            gb -= y / n
    w, b = [w[0] - eta * gw[0], w[1] - eta * gw[1]], b - eta * gb
    if t in (1, 10, 100, 1000, STEPS):
        print(f"{t:6d} {w[0]:7.3f} {w[1]:7.3f} {b:7.3f} {objective(w, b):10.5f}")
print(f"손으로 구한 해의 목적함수 {objective(w_star, b_star):.5f}")


# 3) 커널: 2차 다항 커널 (1 + x·z)² 은 6차원 특징 φ 의 내적과 같다
def phi(x):
    r = math.sqrt(2)
    return (1.0, r * x[0], r * x[1], x[0] ** 2, x[1] ** 2, r * x[0] * x[1])


x, z = (3.0, 5.0), (-1.0, 2.0)
k_direct = (1 + x[0] * z[0] + x[1] * z[1]) ** 2
k_phi = sum(a * c for a, c in zip(phi(x), phi(z)))
print(f"K(x,z) = (1 + x·z)² = {k_direct:.1f},  φ(x)·φ(z) = {k_phi:.1f}")
xor = [((-1, -1), -1), ((-1, 1), 1), ((1, -1), 1), ((1, 1), -1)]
print("XOR 은 특징 x1·x2 하나로 갈린다:", [(p, -p[0] * p[1]) for p, _ in xor])

assert min(margins) == 1.0 and sum(abs(m - 1) < 1e-9 for m in margins) == 2
assert abs(2 / norm - math.dist((1, 1), (3, 3))) < 1e-12  # 마진 폭 = 두 서포트 벡터 사이 거리 2√2
assert abs(w[0] - 0.5) < 0.02 and abs(w[1] - 0.5) < 0.02 and abs(b + 2) < 0.05
assert all(y * f(w, b, p) > 0 for p, y in DATA) and abs(k_direct - k_phi) < 1e-9
assert all(-p[0] * p[1] == y for p, y in xor)
print(f"PASS 최대 마진 해 w={w_star}, b={b_star:g}, 마진 폭 {2 / norm:.3f}; 부분경사 하강 결과 w=({w[0]:.2f},{w[1]:.2f}), b={b:.2f}")
