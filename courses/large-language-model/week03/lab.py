# 3주차 · 신경 바이그램 언어 모형: z = E[x]·Wᵀ, 소프트맥스, 교차 엔트로피의 경사하강 → 개수의 비율과 비교
import math
import random

VOCAB = ["나는", "너는", "밥을", "물을", "먹고", "마시고"]
COUNTS = [[1, 1, 8, 6, 2, 2],        # 행 = 앞 토큰, 열 = 다음 토큰. 모두 1 이상이라 최적해가 유한하다
          [1, 1, 4, 3, 1, 1],        # "너는"의 비율은 "나는"과 거의 같다
          [1, 1, 1, 1, 15, 1],
          [1, 1, 1, 1, 1, 15],
          [6, 4, 1, 4, 1, 1],
          [6, 4, 4, 1, 1, 1]]
D, ETA, STEPS, SEED = 5, 2.0, 600, 3
V, N = len(VOCAB), sum(map(sum, COUNTS))
rng = random.Random(SEED)

def softmax(z):
    m = max(z)                       # 최댓값을 빼도 결과는 같고 넘침을 막는다
    e = [math.exp(v - m) for v in z]
    s = sum(e)
    return [v / s for v in e]

def forward(E, W, x):                # 임베딩은 원-핫 × E, 곧 E 의 x 번째 행을 꺼내는 일이다
    return softmax([sum(e * w for e, w in zip(E[x], col)) for col in W])

def loss(E, W):
    return -sum(c * math.log(p) for x in range(V) for c, p in zip(COUNTS[x], forward(E, W, x))) / N

def grads(E, W):                     # W 는 토큰마다 출력 벡터 한 줄 (V × D)
    gE, gW = [[0.0] * D for _ in E], [[0.0] * D for _ in W]
    for x in range(V):
        p, n = forward(E, W, x), sum(COUNTS[x])
        for y in range(V):
            g = (n * p[y] - COUNTS[x][y]) / N          # ∂L/∂z_y = (예측 개수 − 실제 개수)/N
            for k in range(D):
                gE[x][k] += g * W[y][k]
                gW[y][k] += g * E[x][k]
    return gE, gW

def cosine(a, b):
    return sum(x * y for x, y in zip(a, b)) / math.hypot(*a) / math.hypot(*b)

E = [[rng.gauss(0, 0.5) for _ in range(D)] for _ in range(V)]
W = [[rng.gauss(0, 0.5) for _ in range(D)] for _ in range(V)]
(gE, gW), gap = grads(E, W), 0.0
for M, G in ((E, gE), (W, gW)):      # 중심 차분으로 매개변수 2·V·D개의 기울기를 모두 검산한다
    for row, grow in zip(M, G):
        for k in range(D):
            old = row[k]
            row[k] = old + 1e-5
            hi = loss(E, W)
            row[k] = old - 1e-5
            gap = max(gap, abs((hi - loss(E, W)) / 2e-5 - grow[k]))
            row[k] = old
print(f"V={V}, d={D}: 매개변수 {2 * V * D}개, 기울기와 수치 미분의 최대 차이 {gap:.1e}")

best = [[c / sum(row) for c in row] for row in COUNTS]
H = -sum(c / N * math.log(q) for row, qs in zip(COUNTS, best) for c, q in zip(row, qs) if c)
print(f"균등 모형의 손실 ln V = {math.log(V):.4f}, 개수로 센 답의 손실 H = {H:.4f}")
sim0 = cosine(E[0], E[1])
for step in range(STEPS + 1):
    if step in (0, 10, 50, 200, STEPS):
        print(f"  {step:4d}걸음  손실 {loss(E, W):.4f}  H 와의 차이 {loss(E, W) - H:.6f}")
    if step < STEPS:
        gE, gW = grads(E, W)
        E = [[a - ETA * g for a, g in zip(r, s)] for r, s in zip(E, gE)]
        W = [[a - ETA * g for a, g in zip(r, s)] for r, s in zip(W, gW)]

print("앞 토큰   신경망의 확률 / 개수의 비율")
P = [forward(E, W, x) for x in range(V)]
for name, p, q in zip(VOCAB, P, best):
    print(f"  {name}\t" + " ".join(f"{v:.3f}" for v in p) + "  /  " + " ".join(f"{v:.3f}" for v in q))
kl = sum(sum(c) / N * sum(q * math.log(q / v) for q, v in zip(qs, p) if q) for c, qs, p in zip(COUNTS, best, P))
worst = max(abs(a - b) for p, q in zip(P, best) for a, b in zip(p, q))
sims = sorted(((cosine(E[0], E[j]), VOCAB[j]) for j in range(1, V)), reverse=True)
print(f"최대 확률 차이 {worst:.4f}, KL 의 가중 평균 {kl:.6f}")
print("'나는'과의 코사인 유사도: " + ", ".join(f"{n} {s:.2f}" for s, n in sims) + f"  (학습 전 너는 {sim0:.2f})")

assert gap < 1e-8 and abs(loss(E, W) - H - kl) < 1e-12 and loss(E, W) > H - 1e-12
assert D < V - 1 or min(map(min, COUNTS)) == 0 or worst < 0.01    # d ≥ V-1 이고 0 인 칸이 없으면 개수의 비율에 닿는다
print(f"PASS 손실 {loss(E, W):.4f} = 엔트로피 {H:.4f} + KL {kl:.4f}")
