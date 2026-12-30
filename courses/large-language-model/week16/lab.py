# 16주차 · 작은 언어 모형 처음부터 끝까지: BPE → 어텐션 모형 학습(손으로 쓴 기울기) → 생성 → 평가
# 층 하나, 헤드 하나. W_q·W_kᵀ 를 W 하나로 합치고 값(v)은 입력을 그대로 쓴다. 피드포워드와 층 정규화는 없다.
import math
import random
from collections import Counter

SEED, MERGES, D, EPOCHS, LR, K = 2, 24, 8, 14, 0.25, 0.5
WHEN, WHO, WHAT = ("어제", "내일"), ("나는", "너는", "그는"), ("밥을 먹", "책을 읽", "옷을 입", "문을 열")
ALL = [(f"{t} {s} {o}{('었다', '겠다')[i]}", (i + j + k) % 4 == 0) for i, t in enumerate(WHEN)
       for j, s in enumerate(WHO) for k, o in enumerate(WHAT)]      # 시제는 맨 앞의 낱말이 정한다
TRAIN, TEST = [s for s, held in ALL if not held], [s for s, held in ALL if held]
rng, merges = random.Random(SEED), []

def encode(text):            # 단어 앞에 ▁ 를 붙이고 배운 순서대로 이웃 쌍을 합친다
    out = []
    for word in text.split():
        seq = ["▁"] + list(word)
        for a, b in merges:
            i = 0
            while i < len(seq) - 1:
                if (seq[i], seq[i + 1]) == (a, b):
                    seq[i:i + 2] = [a + b]
                i += 1
        out += seq
    return out

for _ in range(MERGES):      # 학습 문장에서 가장 잦은 쌍 (단어의 경계는 넘지 않는다)
    pairs = Counter(p for s in TRAIN for w in s.split() for t in [encode(w)] for p in zip(t, t[1:]))
    merges += [max(pairs, key=lambda p: (pairs[p], p))] if pairs else []
VOCAB = ["<s>", "</s>"] + sorted({t for s in TRAIN for t in encode(s)})
V = len(VOCAB)
train, test = ([[0] + [VOCAB.index(t) for t in encode(s)] + [1] for s in part] for part in (TRAIN, TEST))
T = max(map(len, train)) - 1

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def add(a, b, c=1.0):        # a ← a + c·b
    for i, y in enumerate(b):
        a[i] += c * y

def softmax(z):
    e = [math.exp(v - max(z)) for v in z]
    return [v / sum(e) for v in e]

def parts(rows):             # 토큰 벡터 E, 위치 벡터 P, 어텐션 W, 출력 U
    return rows[:V], rows[V:V + T], rows[V + T:V + T + D], rows[V + T + D:]

def forward(seq):            # 자리마다 (어텐션 a, 가중 평균 c, h = x + c, 확률 p)
    x = [[e + q for e, q in zip(E[t], P[i])] for i, t in enumerate(seq)]
    keys, out = [[dot(row, v) / math.sqrt(D) for row in W] for v in x], []
    for i, xi in enumerate(x):
        a = softmax([dot(xi, k) for k in keys[:i + 1]])                    # 인과 마스크: 자기까지만 본다
        c = [dot(a, col) for col in zip(*x[:i + 1])]
        h = [u + v for u, v in zip(xi, c)]
        out.append((a, c, h, softmax([dot(h, u) for u in U])))
    return x, keys, out

def zeros(n):
    return [[0.0] * D for _ in range(n)]

def backward(seq):           # 한 문장의 손실 합에 대한 기울기
    grad, (x, keys, out) = zeros(len(params)), forward(seq[:-1])
    (gE, gP, gW, gU), dx, dk = parts(grad), zeros(len(x)), zeros(len(x))
    for i, (a, c, h, p) in enumerate(out):
        dh = [0.0] * D
        for t in range(V):
            dz = p[t] - (t == seq[i + 1])                                  # 교차 엔트로피: p − 정답
            add(dh, U[t], dz)
            add(gU[t], h, dz)
        add(dx[i], dh)                                                     # 잔차 연결
        for j, w in enumerate(a):
            ds = w * (dot(dh, x[j]) - dot(dh, c))                          # 어텐션 점수의 기울기
            add(dx[j], dh, w)                                              # 값, 질의, 키의 차례
            add(dx[i], keys[j], ds)
            add(dk[j], x[i], ds / math.sqrt(D))
    for j in range(len(x)):
        for r in range(D):
            add(gW[r], x[j], dk[j][r])
            add(dx[j], W[r], dk[j][r])
        add(gE[seq[j]], dx[j])
        add(gP[j], dx[j])
    return grad

def neural(seq):             # 자리마다 다음 토큰의 확률분포
    return [o[3] for o in forward(seq)[2]]

def ngram(order):            # 개수 모형: P_m = (개수 + K·P_(m−1)) / (합 + K), 맨 아래는 균등분포
    grams = [tuple(s[i - m:i + 1]) for s in train for i in range(1, len(s)) for m in range(min(order, i + 1))]
    count, total = Counter(grams), Counter(g[:-1] for g in grams)

    def last(ctx):
        lower = last(ctx[1:]) if ctx else [1 / V] * V
        return [(count[ctx + (t,)] + K * q) / (total[ctx] + K) for t, q in enumerate(lower)]
    return lambda seq: [last(tuple(seq[max(0, i - order + 1):i])) for i in range(1, len(seq) + 1)]

def loss(model, seq):        # 문장의 손실 합 (nat)
    return -sum(math.log(p[t]) for p, t in zip(model(seq[:-1]), seq[1:]))

def evaluate(model):         # 처음 보는 문장의 토큰당 손실, 시제를 맞힌 문장 수(동점은 나누어 센다)
    ends = [(model(s[:-2])[-1], s[-2]) for s in test]
    hit = sum((p[t] == max(p)) / p.count(max(p)) for p, t in ends)
    return sum(loss(model, s) for s in test) / sum(len(s) - 1 for s in test), hit

def generate(prompt, temp):  # 온도로 나눈 분포에서 하나씩 뽑아 이어 붙인다
    seq = [0] + [VOCAB.index(t) for t in encode(prompt)]
    while seq[-1] != 1 and len(seq) <= T:
        seq.append(rng.choices(range(V), [q ** (1 / temp) for q in neural(seq)[-1]])[0])
    return "".join(VOCAB[t] for t in seq if t > 1).replace("▁", " ").strip()

print(f"[1] 토큰화: 병합 {len(merges)}번, 어휘 {V}개.  {TEST[0]} → {encode(TEST[0])}")
params = [[rng.gauss(0, 0.3) for _ in range(D)] for _ in range(V + T + D + V)]
E, P, W, U = parts(params)
grad, worst = backward(train[0]), 0.0
for r in range(0, len(params), 3):                 # 행 셋마다 하나씩 중심 차분으로 기울기를 검산한다
    c, pair = r % D, []
    for shift in (1e-5, -2e-5):
        params[r][c] += shift
        pair.append(loss(neural, train[0]))
    params[r][c] += 1e-5
    worst = max(worst, abs((pair[0] - pair[1]) / 2e-5 - grad[r][c]))
print(f"[2] 매개변수 {len(params) * D}개, 역전파와 수치 미분의 가장 큰 차이 {worst:.1e}")
for epoch in range(EPOCHS):
    rng.shuffle(train)
    for s in train:
        for w, g in zip(params, backward(s)):
            add(w, g, -LR * (1 - epoch / EPOCHS))  # 학습률은 직선으로 줄인다
    if epoch % 4 == 1:
        print(f"    에포크 {epoch + 1:2d}  처음 보는 문장의 손실 {evaluate(neural)[0]:.4f}")

print("[3] 생성(온도 0.7): " + " / ".join(generate(f"{t} 그는", 0.7) for t in WHEN for _ in range(3)))
print(f"[4] 평가: 처음 보는 문장 {len(test)}개")
results = {name: evaluate(m) for name, m in (("바이그램", ngram(2)), ("5그램", ngram(5)), ("어텐션", neural))}
for name, (nll, hit) in results.items():
    print(f"    {name}: 손실 {nll:.4f}, 퍼플렉시티 {math.exp(nll):.3f}, 시제 {hit:.1f}/{len(test)}")
look = forward(test[0][:-2])[2][-1][0]
print("    어간 자리의 어텐션: " + ", ".join(f"{VOCAB[t]} {a:.2f}" for t, a in zip(test[0], look)))
best = min(results["바이그램"][0], results["5그램"][0])
assert worst < 1e-6 and all(abs(sum(p) - 1) < 1e-9 for p in ngram(5)(test[0]) + neural(test[0][:-1]))
assert results["어텐션"][0] < best and results["어텐션"][1] == len(test)
print(f"PASS 처음 보는 문장의 손실 {results['어텐션'][0]:.4f} < 개수 모형의 최선 {best:.4f}, 시제는 모두 맞힘")
