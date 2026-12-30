# 11주차 · 미세조정: 손실 마스크와 LoRA (행벡터 표기, W = W0 + (α/r)·A·B)
import math
import random

VOCAB = ["<사용자>", "<도우미>", "<끝>", "수도", "인구", "한국", "일본", "는", "?", "서울", "도쿄", "모름"]
CHATS = [["<사용자>", "한국", "수도", "는", "?", "<도우미>", "서울", "<끝>"],
         ["<사용자>", "일본", "인구", "는", "?", "<도우미>", "모름", "<끝>"]]
MASK_USER = True                          # True: 도우미의 토큰만 손실에 넣는다
SEED, D, R, ALPHA = 11, 12, 2, 4
ETA, STEPS = 0.5, 150
rng = random.Random(SEED)
V, S = len(VOCAB), ALPHA / R


def matrix(rows, cols, sd):
    return [[rng.gauss(0, sd) for _ in range(cols)] for _ in range(rows)]


def matmul(a, b):
    return [[sum(x * y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def rank(m):                              # 가우스 소거로 센 계수
    m, r = [row[:] for row in m], 0
    for c in range(len(m[0])):
        pivot = max(range(r, len(m)), key=lambda i: abs(m[i][c]), default=None)
        if pivot is not None and abs(m[pivot][c]) > 1e-9:
            m[r], m[pivot] = m[pivot], m[r]
            for i in range(r + 1, len(m)):
                m[i] = [x - m[i][c] / m[r][c] * y for x, y in zip(m[i], m[r])]
            r += 1
    return r


E, W0 = matrix(V, D, 0.5), matrix(D, V, 0.5)    # 얼려 둔 임베딩과 사전 학습 가중치
A, B = matrix(D, R, 0.3), [[0.0] * V for _ in range(R)]

pairs = []                                # (입력 토큰, 정답 토큰): 정답은 한 칸 뒤의 토큰
for chat in CHATS:
    start = chat.index("<도우미>")
    for t in range(len(chat) - 1):
        used = t >= start or not MASK_USER
        pairs += [(VOCAB.index(chat[t]), VOCAB.index(chat[t + 1]))] if used else []
        if chat is CHATS[0]:
            print(f"  {chat[t]} → {chat[t + 1]}  손실에 {'넣음' if used else '뺌'}")


def merged(a, b):
    return [[w + S * d for w, d in zip(*rows)] for rows in zip(W0, matmul(a, b))]


def loss_grad(w):                         # 평균 교차 엔트로피와 G = ∂L/∂W
    loss, g = 0.0, [[0.0] * V for _ in range(D)]
    for i, target in pairs:
        z = matmul([E[i]], w)[0]
        e = [math.exp(v) for v in z]
        p = [v / sum(e) for v in e]
        loss -= math.log(p[target]) / len(pairs)
        for j in range(D):
            for k in range(V):
                g[j][k] += E[i][j] * (p[k] - (k == target)) / len(pairs)
    return loss, g


def lora_grads(a, b):                     # ∂L/∂A = s·G·Bᵀ,  ∂L/∂B = s·Aᵀ·G
    loss, g = loss_grad(merged(a, b))
    return loss, *([[S * v for v in row] for row in m] for m in (matmul(g, list(zip(*b))), matmul(list(zip(*a)), g)))


def size(m):
    return math.sqrt(sum(v * v for row in m for v in row))


full, small = D * V, R * (D + V)
print(f"매개변수: 전체 {full}개, LoRA {small}개 ({small / full:.1%})")
print("단계    손실    |∂A|     |∂B|    ΔW의 계수")
history = []
for step in range(STEPS + 1):
    loss, ga, gb = lora_grads(A, B)
    history.append((loss, size(ga), size(gb)))
    if step in (0, 1, 10, 50, STEPS):
        print(f"{step:4d} {loss:8.4f} {size(ga):8.4f} {size(gb):8.4f} {rank(matmul(A, B)):6d}")
    if step == 1:                         # 기울기 검산: 중심 차분
        for m, g, i, j in ((A, ga, 0, R - 1), (B, gb, R - 1, 9)):
            m[i][j] += 1e-5
            high = loss_grad(merged(A, B))[0]
            m[i][j] -= 2e-5
            assert abs((high - loss_grad(merged(A, B))[0]) / 2e-5 - g[i][j]) < 1e-7
            m[i][j] += 1e-5
    if step < STEPS:
        A = [[x - ETA * y for x, y in zip(*rows)] for rows in zip(A, ga)]
        B = [[x - ETA * y for x, y in zip(*rows)] for rows in zip(B, gb)]

x = [E[VOCAB.index("<도우미>")]]
apart = [u + S * v for u, v in zip(matmul(x, W0)[0], matmul(matmul(x, A), B)[0])]
together = matmul(x, merged(A, B))[0]
print(f"병합 전후 로짓의 최대 차이 {max(abs(u - v) for u, v in zip(apart, together)):.1e}")
assert history[0][1] == 0 and history[0][2] > 0            # B = 0 이면 첫 단계에는 B 만 움직인다
assert max(abs(u - v) for u, v in zip(apart, together)) < 1e-12 and rank(matmul(A, B)) <= R
assert history[-1][0] < history[0][0] / 2
print(f"PASS LoRA {small}개 매개변수로 손실 {history[0][0]:.3f} → {history[-1][0]:.3f}, ΔW의 계수는 {R} 이하")
