# 4주차 · 로지스틱 회귀: 교차 엔트로피를 배치 경사하강법으로 줄이고 결정 경계를 구한다
import math

X = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]    # 공부 시간
Y = [0, 0, 0, 0, 1, 0, 1, 1, 1, 1]                        # 합격 여부 (선형 분리가 안 되는 자료)
ETA, STEPS = 0.5, 8000
n = len(X)


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))


def loss(w, b):                      # J = −(1/n) Σ [ y·ln p + (1−y)·ln(1−p) ],  p = σ(w·x + b)
    total = 0.0
    for x, y in zip(X, Y):
        p = sigmoid(w * x + b)
        total -= y * math.log(p) + (1 - y) * math.log(1 - p)
    return total / n


def gradient(w, b):                  # ∂J/∂w = (1/n) Σ (p − y)·x,  ∂J/∂b = (1/n) Σ (p − y)
    diff = [sigmoid(w * x + b) - y for x, y in zip(X, Y)]
    return sum(d * x for d, x in zip(diff, X)) / n, sum(diff) / n


# 수치 미분으로 기울기 공식을 검산한다
h = 1e-6
gw, gb = gradient(1.0, -2.0)
num_gw = (loss(1.0 + h, -2.0) - loss(1.0 - h, -2.0)) / (2 * h)
num_gb = (loss(1.0, -2.0 + h) - loss(1.0, -2.0 - h)) / (2 * h)
print(f"(w,b)=(1,-2) 에서 공식 ({gw:.6f}, {gb:.6f}) / 수치 미분 ({num_gw:.6f}, {num_gb:.6f})")

print(" 반복       w         b      손실 J")
w = b = 0.0
history = []
for t in range(STEPS + 1):
    history.append(loss(w, b))
    if t in (0, 1, 10, 100, 1000, STEPS):
        print(f"{t:5d} {w:9.4f} {b:9.4f} {history[-1]:9.5f}")
    gw_t, gb_t = gradient(w, b)
    if t < STEPS:
        w, b = w - ETA * gw_t, b - ETA * gb_t

boundary = -b / w                    # p = 0.5 가 되는 곳: w·x + b = 0
pred = [1 if sigmoid(w * x + b) >= 0.5 else 0 for x in X]
acc = sum(p == y for p, y in zip(pred, Y)) / n
print(f"결정 경계 x = {boundary:.3f},  학습 정확도 {acc:.1f}")
for x in (2.0, 2.75, 4.0):
    print(f"  x={x:4.2f}  p(합격)={sigmoid(w * x + b):.3f}")
print(f"x 가 1 늘 때 승산(odds)은 e^w = {math.exp(w):.2f} 배")

first_gw, first_gb = gradient(0.0, 0.0)
assert abs(history[0] - math.log(2)) < 1e-12              # w=b=0 이면 모든 p=0.5, 손실 ln 2
assert abs(first_gw - (-0.575)) < 1e-12 and first_gb == 0.0
assert abs(gw - num_gw) < 1e-6 and abs(gb - num_gb) < 1e-6
assert all(a >= c - 1e-12 for a, c in zip(history, history[1:]))   # 손실은 늘지 않는다
assert max(abs(g) for g in gradient(w, b)) < 1e-6 and acc == 0.8
print(f"PASS w={w:.3f}, b={b:.3f}, 경계 x={boundary:.2f}, 손실 {history[0]:.4f} -> {history[-1]:.4f}")
