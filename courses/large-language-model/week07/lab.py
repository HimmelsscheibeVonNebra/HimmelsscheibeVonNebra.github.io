# 7주차 · 사전 학습: 한 층 어텐션 모형의 역전파, 기울기 검산, AdamW, 학습률 일정, 기울기 자르기
import math
import random

V, T, D, SEED = 3, 4, 6, 3                           # 어휘 3, 입력 길이 4, 폭 6
STEPS, WARMUP, LR, DECAY, CLIP = 50, 5, 0.15, 0.01, 0.15
B1, B2, EPS = 0.9, 0.99, 1e-8
rng = random.Random(SEED)
DATA = [[a, b, a, b, a] for a in range(V) for b in range(V)]     # 두 글자가 번갈아 나오는 문장 전부
SHAPE = {"E": (V, D), "P": (T, D), "Q": (D, D), "K": (D, D), "W": (D, D), "U": (D, V)}
par = {n: [[rng.gauss(0, 0.3) for _ in range(c)] for _ in range(r)] for n, (r, c) in SHAPE.items()}


def times(x, M):                                     # 행벡터 × 행렬
    return [sum(a * b for a, b in zip(x, col)) for col in zip(*M)]


def softmax(z):
    e = [math.exp(v - max(z)) for v in z]
    s = sum(e)
    return [v / s for v in e]


def forward(p, seq):                                 # x = E + P,  y = x + 어텐션(x),  로짓 = y·U
    X = [[a + b for a, b in zip(p["E"][seq[t]], p["P"][t])] for t in range(T)]
    Q, K, W = ([times(x, p[n]) for x in X] for n in "QKW")
    A = [softmax([sum(a * b for a, b in zip(Q[t], K[j])) / math.sqrt(D) for j in range(t + 1)]) for t in range(T)]
    Y = [[x + sum(A[t][j] * W[j][i] for j in range(t + 1)) for i, x in enumerate(X[t])] for t in range(T)]
    return X, Q, K, W, A, Y, [softmax(times(y, p["U"])) for y in Y]


def loss(p, data):                                   # 정답은 한 칸 뒤의 토큰 seq[t + 1]
    return -sum(math.log(P[t][s[t + 1]]) for s in data for P in [forward(p, s)[-1]] for t in range(T)) / len(data) / T


def outer(G, x, g):                                  # G += xᵀg  (들어온 값 × 되돌아온 기울기)
    for row, a in zip(G, x):
        for i, b in enumerate(g):
            row[i] += a * b


def backward(p, data):
    G, n = {k: [[0.0] * c for _ in range(r)] for k, (r, c) in SHAPE.items()}, len(data) * T
    for seq in data:
        X, Q, K, W, A, Y, P = forward(p, seq)
        dX, dQ, dK, dW = ([[0.0] * D for _ in range(T)] for _ in range(4))
        for t in range(T):
            dz = [(P[t][v] - (v == seq[t + 1])) / n for v in range(V)]         # ∂L/∂로짓 = p − 정답
            outer(G["U"], Y[t], dz)
            dy = [sum(u * g for u, g in zip(row, dz)) for row in p["U"]]
            outer(dX, [float(j == t) for j in range(T)], dy)                   # 잔차 경로
            outer(dW, A[t], dy)
            c = [sum(g * w for g, w in zip(dy, W[j])) for j in range(t + 1)]   # ∂L/∂A
            mean = sum(a * g for a, g in zip(A[t], c))
            ds = [a * (g - mean) / math.sqrt(D) for a, g in zip(A[t], c)]      # 소프트맥스를 거꾸로
            for j, s in enumerate(ds):
                dQ[t] = [g + s * k for g, k in zip(dQ[t], K[j])]
                dK[j] = [g + s * q for g, q in zip(dK[j], Q[t])]
        for name, dM in (("Q", dQ), ("K", dK), ("W", dW)):
            for t in range(T):
                outer(G[name], X[t], dM[t])
                dX[t] = [g + sum(m * d for m, d in zip(row, dM[t])) for g, row in zip(dX[t], p[name])]
        for t in range(T):
            for M, r in ((G["E"], seq[t]), (G["P"], t)):
                M[r] = [a + b for a, b in zip(M[r], dX[t])]
    return G


probe, worst = DATA[1:3], {}
grad = backward(par, probe)
for name, (r, c) in SHAPE.items():                   # 행렬마다 네 칸을 골라 중심 차분과 비교한다
    worst[name] = 0.0
    for i, j in [(rng.randrange(r), rng.randrange(c)) for _ in range(4)]:
        keep, side = par[name][i][j], []
        for h in (1e-5, -1e-5):
            par[name][i][j] = keep + h
            side.append(loss(par, probe))
        par[name][i][j] = keep
        worst[name] = max(worst[name], abs((side[0] - side[1]) / 2e-5 - grad[name][i][j]))
print("역전파와 수치 미분의 차이:", " ".join(f"{n} {'1e-8 미만' if w < 1e-8 else format(w, '.0e')}" for n, w in worst.items()))


def rate(step):                                      # 선형 예열 뒤 코사인 감소
    if step <= WARMUP:
        return LR * step / WARMUP
    return LR * 0.5 * (1 + math.cos(math.pi * (step - WARMUP) / (STEPS - WARMUP)))


floor, start = math.log(V) / T, loss(par, DATA)      # 첫 예측만 알 수 없으므로 손실의 하한은 ln V / T
m, v = ({n: [[0.0] * c for _ in range(r)] for n, (r, c) in SHAPE.items()} for _ in range(2))
print(f"하한 {floor:.4f}, 바이그램의 한계 {math.log(V):.4f}\n단계  손실    기울기 크기  학습률")
print(f"{0:3d}  {start:.4f}")
for step in range(1, STEPS + 1):
    G, lr = backward(par, DATA), rate(step)
    norm = math.sqrt(sum(g * g for M in G.values() for r in M for g in r))
    scale = min(1.0, CLIP / norm)                    # 전체 크기가 CLIP 을 넘으면 방향은 두고 줄인다
    for n in SHAPE:
        for w, g, mm, vv in zip(par[n], G[n], m[n], v[n]):
            for i in range(len(w)):
                mm[i] = B1 * mm[i] + (1 - B1) * g[i] * scale
                vv[i] = B2 * vv[i] + (1 - B2) * (g[i] * scale) ** 2
                step_i = mm[i] / (1 - B1 ** step) / (math.sqrt(vv[i] / (1 - B2 ** step)) + EPS)
                w[i] -= lr * step_i + lr * DECAY * w[i]                        # AdamW: 감쇠를 따로 뺀다
    if step in (1, 5, 10, 20, 30, STEPS):
        print(f"{step:3d}  {loss(par, DATA):.4f}  {norm:.4f}       {lr:.4f}")

final, A = loss(par, DATA), forward(par, [0, 1, 0, 1, 0])[4]
print("문장 0 1 0 1 의 어텐션:", " / ".join(" ".join(f"{a:.2f}" for a in row) for row in A))
assert max(worst.values()) < 1e-8
assert floor - 1e-12 <= final < floor + 0.1 and start > 1.0
print(f"PASS 역전파가 수치 미분과 맞고, 손실이 {start:.3f} 에서 하한 {floor:.3f} 근처 {final:.3f} 까지 준다")
