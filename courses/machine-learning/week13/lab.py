# 13주차 · 신경망: 퍼셉트론의 한계와 2-2-1 다층 퍼셉트론의 역전파 (XOR)
import math
import random

XS = [(0, 0), (0, 1), (1, 0), (1, 1)]
AND, XOR = [0, 0, 0, 1], [0, 1, 1, 0]
SEED, ETA, EPOCHS = 1, 1.0, 3000


def perceptron(targets, epochs=20):  # 틀렸을 때만 w ← w + (t − y)·x,  b ← b + (t − y)
    w, b = [0, 0], 0
    for epoch in range(1, epochs + 1):
        mistakes = 0
        for x, t in zip(XS, targets):
            y = 1 if w[0] * x[0] + w[1] * x[1] + b > 0 else 0
            if y != t:
                w, b, mistakes = [w[0] + (t - y) * x[0], w[1] + (t - y) * x[1]], b + (t - y), mistakes + 1
        if mistakes == 0:
            return epoch, w, b
    return None, w, b


and_epoch, and_w, and_b = perceptron(AND)
xor_epoch, _, _ = perceptron(XOR)
print(f"퍼셉트론 AND: {and_epoch}번째 에포크에 오류 0, w={and_w}, b={and_b}")
print(f"퍼셉트론 XOR: 20 에포크 안에 수렴 {'함' if xor_epoch else '못 함'} (선형 분리 불가)")


def sig(z):
    return 1 / (1 + math.exp(-z))


def forward(p, x):                   # p = [w11, w12, b1, w21, w22, b2, v1, v2, c]
    h1 = sig(p[0] * x[0] + p[1] * x[1] + p[2])
    h2 = sig(p[3] * x[0] + p[4] * x[1] + p[5])
    return h1, h2, sig(p[6] * h1 + p[7] * h2 + p[8])


def loss(p):                         # 교차 엔트로피의 평균
    return -sum(t * math.log(forward(p, x)[2]) + (1 - t) * math.log(1 - forward(p, x)[2])
                for x, t in zip(XS, XOR)) / 4


def backprop(p):
    g = [0.0] * 9
    for x, t in zip(XS, XOR):
        h1, h2, y = forward(p, x)
        d_out = y - t                                     # δ_출력 = ∂L/∂z_출력 = ŷ − t
        d1 = d_out * p[6] * h1 * (1 - h1)                 # δ_j = δ_출력·v_j·h_j(1 − h_j)  (연쇄 법칙)
        d2 = d_out * p[7] * h2 * (1 - h2)
        for k, v in enumerate((d1 * x[0], d1 * x[1], d1, d2 * x[0], d2 * x[1], d2, d_out * h1, d_out * h2, d_out)):
            g[k] += v / 4
    return g


rng = random.Random(SEED)
p = [rng.uniform(-1, 1) for _ in range(9)]
g = backprop(p)
numeric = []
for k in range(9):                   # 중심 차분으로 기울기 9개를 검산한다
    hi, lo = p[:], p[:]
    hi[k] += 1e-6
    lo[k] -= 1e-6
    numeric.append((loss(hi) - loss(lo)) / 2e-6)
gap = max(abs(a - b) for a, b in zip(g, numeric))
print("역전파 기울기 : " + " ".join(f"{v:+.4f}" for v in g))
print("수치 미분     : " + " ".join(f"{v:+.4f}" for v in numeric))
print(f"가장 큰 차이 {gap:.1e}")

print("에포크    손실     출력(00, 01, 10, 11)")
for epoch in range(EPOCHS + 1):
    if epoch in (0, 100, 500, 1000, EPOCHS):
        outs = [forward(p, x)[2] for x in XS]
        print(f"{epoch:6d} {loss(p):8.4f}   " + "  ".join(f"{o:.3f}" for o in outs))
    if epoch < EPOCHS:
        p = [w - ETA * d for w, d in zip(p, backprop(p))]
pred = [round(forward(p, x)[2]) for x in XS]
print("은닉층이 만든 표현 (h1, h2):", [tuple(round(h, 2) for h in forward(p, x)[:2]) for x in XS])

assert and_epoch is not None and xor_epoch is None
assert all((1 if and_w[0] * x[0] + and_w[1] * x[1] + and_b > 0 else 0) == t for x, t in zip(XS, AND))
assert gap < 1e-8 and pred == XOR and loss(p) < 0.05
print(f"PASS 퍼셉트론은 AND 만 배우고, 2-2-1 신경망은 역전파로 XOR 을 배운다 (손실 {loss(p):.4f})")
