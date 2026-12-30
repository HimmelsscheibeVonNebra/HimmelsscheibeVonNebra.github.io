# 6주차 · 트랜스포머 블록: 층 정규화, 인과 어텐션, 피드포워드, 잔차 연결, 매개변수와 곱셈 수
import math
import random

T, D, HEADS, D_FF, LAYERS, SEED = 4, 8, 2, 32, 3, 6
rng = random.Random(SEED)
mults = 0                                            # 행렬 곱에서 한 곱셈의 수


def matmul(A, B):
    global mults
    mults += len(A) * len(B) * len(B[0])
    return [[sum(a * b for a, b in zip(row, col)) for col in zip(*B)] for row in A]


def add(A, B):
    return [[a + b for a, b in zip(r, s)] for r, s in zip(A, B)]


def layer_norm(X, gain, bias, eps=1e-5):             # 토큰마다(행마다) 평균 0, 분산 1 로 맞춘다
    out = []
    for x in X:
        mu = sum(x) / len(x)
        sd = math.sqrt(sum((v - mu) ** 2 for v in x) / len(x) + eps)
        out.append([g * (v - mu) / sd + b for v, g, b in zip(x, gain, bias)])
    return out


def attention(X, p):                                 # 인과 마스크가 있는 멀티헤드 셀프 어텐션
    Q, K, V = (matmul(X, p[n]) for n in ("WQ", "WK", "WV"))
    dk, joined = D // HEADS, [[] for _ in X]
    for h in range(HEADS):
        q, k, v = ([r[h * dk:(h + 1) * dk] for r in M] for M in (Q, K, V))
        A = []
        for t, row in enumerate(matmul(q, [list(c) for c in zip(*k)])):
            e = [math.exp(s / math.sqrt(dk)) if j <= t else 0.0 for j, s in enumerate(row)]
            A.append([a / sum(e) for a in e])
        joined = [j + o for j, o in zip(joined, matmul(A, v))]
    return matmul(joined, p["WO"])


def feed_forward(X, p):                              # 토큰마다 따로: d → d_ff → ReLU → d
    return matmul([[max(0.0, v) for v in r] for r in matmul(X, p["W1"])], p["W2"])


def block(X, p):                                     # 앞 정규화(pre-norm): x + F(LN(x))
    X = add(X, attention(layer_norm(X, p["g1"], p["b1"]), p))
    return add(X, feed_forward(layer_norm(X, p["g2"], p["b2"]), p))


def new_block():
    def mat(n, m):
        return [[rng.gauss(0, 1 / math.sqrt(n)) for _ in range(m)] for _ in range(n)]
    p = {n: mat(D, D) for n in ("WQ", "WK", "WV", "WO")}
    p.update(W1=mat(D, D_FF), W2=mat(D_FF, D), g1=[1.0] * D, b1=[0.0] * D, g2=[1.0] * D, b2=[0.0] * D)
    return p


def rms(X):
    return math.sqrt(sum(v * v for r in X for v in r) / (len(X) * D))


demo = layer_norm([[1.0, 2.0, 3.0, 6.0]], [1.0] * 4, [0.0] * 4, eps=0.0)[0]
print("LN(1, 2, 3, 6) =", " ".join(f"{v:+.4f}" for v in demo))
X = [[rng.gauss(0, 1) for _ in range(D)] for _ in range(T)]
blocks = [new_block() for _ in range(LAYERS)]
print(f"입력의 크기(rms) {rms(X):.3f}")
Y = X
for i, p in enumerate(blocks):
    mults = 0
    Y = block(Y, p)
    print(f"블록 {i + 1} 뒤의 크기 {rms(Y):.3f}   곱셈 {mults}")

n_mult = mults
n_param = sum(len(r) if isinstance(r, list) else 1 for M in blocks[0].values() for r in M)
f_param = 4 * D * D + 2 * D * D_FF + 4 * D
f_attn, f_ff = 4 * T * D * D + 2 * T * T * D, 2 * T * D * D_FF
print(f"블록의 매개변수: 센 값 {n_param}, 식 4d² + 2·d·d_ff + 4d = {f_param}")
print(f"블록의 곱셈: 센 값 {n_mult}, 식 어텐션 {f_attn} + 피드포워드 {f_ff} = {f_attn + f_ff}")

Y2 = X[:2] + [[v + 1.0 for v in X[2][:4]] + X[2][4:]] + X[3:]     # 세 번째 토큰만 바꾼다
for p in blocks:
    Y2 = block(Y2, p)
moved = [max(abs(a - b) for a, b in zip(r, s)) for r, s in zip(Y, Y2)]
print("세 번째 토큰을 바꿨을 때 위치별 출력 변화:", " ".join(f"{m:.3f}" for m in moved))

assert abs(sum(demo)) < 1e-12 and abs(sum(v * v for v in demo) / 4 - 1) < 1e-12
assert n_param == f_param and n_mult == f_attn + f_ff
assert moved[0] == moved[1] == 0.0 and moved[2] > 0.01 and moved[3] > 0.001
print(f"PASS 블록 하나의 매개변수 {n_param}개와 곱셈 {n_mult}번이 식과 맞고, 미래 토큰은 과거에 영향이 없다")
