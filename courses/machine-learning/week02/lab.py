# 2주차 · 선형 회귀: 배치 경사하강법을 손으로 추적하고 닫힌 해와 비교한다
X = [1.0, 2.0, 3.0, 4.0, 5.0]        # 공부 시간
Y = [3.0, 5.0, 4.0, 6.0, 7.0]        # 점수
ETA, STEPS = 0.05, 3000              # 학습률과 반복 횟수
n = len(X)


def cost(w, b):                      # J(w,b) = (1/2n) Σ (w·x + b − y)²
    return sum((w * x + b - y) ** 2 for x, y in zip(X, Y)) / (2 * n)


def gradient(w, b):                  # ∂J/∂w = (1/n) Σ (ŷ − y)·x,  ∂J/∂b = (1/n) Σ (ŷ − y)
    err = [w * x + b - y for x, y in zip(X, Y)]
    return sum(e * x for e, x in zip(err, X)) / n, sum(err) / n


def descend(eta, steps, log=()):
    w = b = 0.0
    for t in range(steps + 1):
        gw, gb = gradient(w, b)
        if t in log:
            print(f"{t:5d}  w={w:8.4f}  b={b:8.4f}  J={cost(w, b):9.5f}  기울기=({gw:8.4f}, {gb:8.4f})")
        if t < steps:
            w, b = w - eta * gw, b - eta * gb             # 두 값을 동시에 갱신한다
    return w, b


# 닫힌 해: w = Sxy / Sxx, b = ȳ − w·x̄
mx, my = sum(X) / n, sum(Y) / n
sxy = sum((x - mx) * (y - my) for x, y in zip(X, Y))
sxx = sum((x - mx) ** 2 for x in X)
w_star = sxy / sxx
b_star = my - w_star * mx
print(f"닫힌 해: Sxy={sxy}, Sxx={sxx}, w*={w_star}, b*={b_star:.4f}, J*={cost(w_star, b_star):.4f}")

print(" 반복  가중치      절편        비용       (∂J/∂w, ∂J/∂b)")
w, b = descend(ETA, STEPS, log=(0, 1, 2, 10, 100, 1000, STEPS))

# 수치 미분으로 기울기 공식을 검산한다
h = 1e-6
num_gw = (cost(0.5 + h, 1.0) - cost(0.5 - h, 1.0)) / (2 * h)
num_gb = (cost(0.5, 1.0 + h) - cost(0.5, 1.0 - h)) / (2 * h)
gw, gb = gradient(0.5, 1.0)
print(f"(w,b)=(0.5,1.0) 에서 공식 ({gw:.4f}, {gb:.4f}) / 수치 미분 ({num_gw:.4f}, {num_gb:.4f})")

w_big, b_big = descend(0.2, 20)      # 학습률이 너무 크면 발산한다
print(f"학습률 0.2 로 20번: w={w_big:.1f}, b={b_big:.1f}, J={cost(w_big, b_big):.1f}")

assert gradient(0.0, 0.0) == (-16.8, -5.0) and cost(0.0, 0.0) == 13.5
assert abs(gw - num_gw) < 1e-6 and abs(gb - num_gb) < 1e-6
assert abs(w - w_star) < 1e-6 and abs(b - b_star) < 1e-6
assert cost(w_big, b_big) > cost(0.0, 0.0)
print(f"PASS 경사하강법이 닫힌 해 w={w_star}, b={b_star:.1f} 에 수렴, 최소 비용 {cost(w, b):.2f}")
