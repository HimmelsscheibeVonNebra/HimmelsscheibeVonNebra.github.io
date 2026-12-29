# 9주차 실습: 선형회귀 y = w·x + b 를 경사하강법으로 직접 학습시킨다
XS = [1.0, 2.0, 3.0, 4.0]        # 입력
YS = [3.0, 5.0, 7.0, 9.0]        # 정답 (y = 2x + 1 에서 만든 합성 데이터)
LEARNING_RATE = 0.05
STEPS = 2000
NEW_X = 10.0                     # 학습에 쓰지 않은 입력

def predict(w, b, x):
    return w * x + b

def mse(w, b):
    return sum((predict(w, b, x) - y) ** 2 for x, y in zip(XS, YS)) / len(XS)

def gradient(w, b):
    """MSE를 w, b로 미분한 값: (2/n)Σ(오차·x), (2/n)Σ(오차)"""
    n = len(XS)
    errors = [predict(w, b, x) - y for x, y in zip(XS, YS)]
    return 2 / n * sum(e * x for e, x in zip(errors, XS)), 2 / n * sum(errors)

def train(lr, steps, report=()):
    w, b, history = 0.0, 0.0, [mse(0.0, 0.0)]
    for step in range(1, steps + 1):
        dw, db = gradient(w, b)
        w, b = w - lr * dw, b - lr * db          # 기울기의 반대 방향으로 한 걸음
        history.append(mse(w, b))
        if step in report:
            print(f"  {step:>5}   {w:8.4f} {b:8.4f}   {history[-1]:.6f}")
    return w, b, history

print("[1] 첫 걸음 (w=0, b=0 에서 시작)")
dw, db = gradient(0.0, 0.0)
print(f"  손실 {mse(0, 0):.2f}, 기울기 dw={dw:.2f}, db={db:.2f}")
print(f"  갱신: w = 0 - {LEARNING_RATE}×({dw:.0f}) = {-LEARNING_RATE * dw:.2f}, "
      f"b = 0 - {LEARNING_RATE}×({db:.0f}) = {-LEARNING_RATE * db:.2f}")

eps = 1e-6                                       # 작은 차이로 기울기를 검산한다
numeric = (mse(eps, 0.0) - mse(-eps, 0.0)) / (2 * eps)
print(f"  수치 미분으로 본 dw ≈ {numeric:.4f}")

print("[2] 학습 기록")
print("   걸음        w        b   손실")
w, b, history = train(LEARNING_RATE, STEPS, report=(1, 2, 10, 100, 1000, STEPS))
print(f"[3] 새 입력 x={NEW_X:g} 의 예측 {predict(w, b, NEW_X):.3f}")

big = train(0.2, 5)[2]
print("[4] 학습률 0.2 로 5걸음의 손실:", " → ".join(f"{v:.0f}" for v in big))

n, mx, my = len(XS), sum(XS) / len(XS), sum(YS) / len(YS)      # 최소제곱 직선의 공식으로 정답을 따로 구한다
best_w = sum((x - mx) * (y - my) for x, y in zip(XS, YS)) / sum((x - mx) ** 2 for x in XS)
best_b = my - best_w * mx
assert abs(numeric - dw) < 1e-4 and history[-1] < history[0]
assert abs(w - best_w) < 1e-2 and abs(b - best_b) < 1e-2
if (XS, YS, LEARNING_RATE) == ([1.0, 2.0, 3.0, 4.0], [3.0, 5.0, 7.0, 9.0], 0.05):
    assert (dw, db) == (-35.0, -12.0) and abs(history[1] - 1.12875) < 1e-9
    assert abs(predict(w, b, 10.0) - 21) < 1e-2
assert big[-1] > big[0]                          # 학습률이 너무 크면 손실이 커진다
print(f"PASS 경사하강법이 w≈{w:.3f}, b≈{b:.3f} 로 수렴 (최소제곱 해 {best_w:.3f}, {best_b:.3f})")
