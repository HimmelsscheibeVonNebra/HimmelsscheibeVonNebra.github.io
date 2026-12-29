# 10주차 실습: 퍼셉트론으로 AND·OR, 단일 퍼셉트론의 XOR 한계, 은닉층으로 XOR 표현, 기울기 검산
import math

INPUTS = [(0, 0), (0, 1), (1, 0), (1, 1)]
AND, OR, XOR = [0, 0, 0, 1], [0, 1, 1, 1], [0, 1, 1, 0]
EPOCHS = 20

def perceptron(w1, w2, b, x1, x2):
    return 1 if w1 * x1 + w2 * x2 + b > 0 else 0      # 가중합이 0보다 클 때만 1

def learn(targets, epochs=EPOCHS):
    """퍼셉트론 학습 규칙: 틀린 만큼 가중치를 입력 방향으로 옮긴다."""
    w1 = w2 = b = 0.0
    errors_per_epoch = []
    for _ in range(epochs):
        errors = 0
        for (x1, x2), t in zip(INPUTS, targets):
            diff = t - perceptron(w1, w2, b, x1, x2)
            if diff:
                errors += 1
                w1, w2, b = w1 + diff * x1, w2 + diff * x2, b + diff
        errors_per_epoch.append(errors)
        if errors == 0:
            break
    return (w1, w2, b), errors_per_epoch

def relu(v):
    return max(0, v)

def mlp_xor(x1, x2):
    h1 = relu(x1 + x2)            # 은닉 뉴런 1: 켜진 입력의 수
    h2 = relu(x1 + x2 - 1)        # 은닉 뉴런 2: 둘 다 켜졌을 때만 1
    return h1, h2, h1 - 2 * h2    # 출력: h1 − 2·h2

print("[1] 고정 가중치 퍼셉트론 (w1=w2=1)")
print("  x1 x2 | AND(b=-1.5) OR(b=-0.5)")
for x1, x2 in INPUTS:
    print(f"   {x1}  {x2} |     {perceptron(1, 1, -1.5, x1, x2)}          {perceptron(1, 1, -0.5, x1, x2)}")
assert [perceptron(1, 1, -1.5, *x) for x in INPUTS] == AND
assert [perceptron(1, 1, -0.5, *x) for x in INPUTS] == OR
assert [perceptron(-1, 0, 0.5, x, 0) for x in (0, 1)] == [1, 0]        # NOT

print("[2] 학습 규칙으로 배우기: 에포크별 오답 수")
results = {}
for name, targets in (("AND", AND), ("OR", OR), ("XOR", XOR)):
    weights, errors = learn(targets)
    results[name] = errors
    print(f"  {name:<3} {errors}  최종 (w1, w2, b) = {weights}")
assert results["AND"][-1] == 0 and results["OR"][-1] == 0
assert min(results["XOR"]) >= 1 and len(results["XOR"]) == EPOCHS      # 끝까지 오답이 남는다

print("[3] 은닉층(ReLU 2개)으로 XOR 표현")
print("  x1 x2 | h1 h2 | 출력")
for (x1, x2), t in zip(INPUTS, XOR):
    h1, h2, y = mlp_xor(x1, x2)
    assert y == t
    print(f"   {x1}  {x2} |  {h1}  {h2} |  {y}")

print("[4] 연쇄법칙으로 구한 기울기와 수치 미분 비교 (시그모이드 뉴런 하나)")
sigmoid = lambda z: 1 / (1 + math.exp(-z))
loss = lambda w, b, x, t: (sigmoid(w * x + b) - t) ** 2
w, b, x, t = 0.5, 0.0, 2.0, 1.0
y = sigmoid(w * x + b)
dw = 2 * (y - t) * y * (1 - y) * x               # dL/dy · dy/dz · dz/dw
numeric = (loss(w + 1e-6, b, x, t) - loss(w - 1e-6, b, x, t)) / 2e-6
print(f"  출력 y={y:.4f}, 손실 {loss(w, b, x, t):.4f}, dL/dw={dw:.4f}, 수치 미분 {numeric:.4f}")
new_w = w - 0.5 * dw
print(f"  w를 {w} → {new_w:.4f} 로 갱신하면 손실 {loss(new_w, b, x, t):.4f}")
assert abs(dw - numeric) < 1e-6 and loss(new_w, b, x, t) <= loss(w, b, x, t)
print("PASS AND·OR는 퍼셉트론 하나로, XOR는 은닉층을 둔 뒤에야 네 입력 모두 정답")
