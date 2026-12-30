# 5주차 · 멀티헤드 어텐션과 위치 정보: 헤드 나누기, 순서를 모르는 어텐션, 사인파, RoPE
import math
import random

X = [[2, 0, 0, 1], [0, 2, 2, 0], [2, 0, 2, 0]]     # 토큰 3개, d = 4 (앞 두 칸은 헤드 1, 뒤 두 칸은 헤드 2)
H, BASE, SEED = 2, 10000.0, 5
rng = random.Random(SEED)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def softmax(z):
    e = [math.exp(v - max(z)) for v in z]
    return [v / sum(e) for v in e]


def matmul(A, B):
    return [[dot(row, col) for col in zip(*B)] for row in A]


def attention(Q, K, V, causal=False):               # softmax(QKᵀ/√d_k)·V
    A = []
    for t, q in enumerate(Q):
        z = [dot(q, k) / math.sqrt(len(q)) for k in K]
        A.append(softmax([s if not causal or j <= t else -1e9 for j, s in enumerate(z)]))
    return A, matmul(A, V)


def multihead(X, h, W=None, causal=False):          # W = (W_Q, W_K, W_V, W_O), 없으면 모두 단위행렬
    Q, K, V = (matmul(X, M) for M in W[:3]) if W else (X, X, X)
    dk, maps, outs = len(X[0]) // h, [], []
    for i in range(h):                              # 헤드 i 는 i·d_k 부터 d_k 칸만 본다
        A, O = attention(*([r[i * dk:(i + 1) * dk] for r in M] for M in (Q, K, V)), causal)
        maps.append(A)
        outs.append(O)
    joined = [sum((O[t] for O in outs), []) for t in range(len(X))]
    return maps, matmul(joined, W[3]) if W else joined


def far(A, B):                                      # 두 행렬의 가장 큰 차이
    return max(abs(a - b) for r, s in zip(A, B) for a, b in zip(r, s))


maps, out = multihead(X, H)
one, _ = multihead(X, 1)
print("토큰 3 이 토큰 1, 2, 3 에 주는 가중치")
for name, A in (("헤드 1", maps[0]), ("헤드 2", maps[1]), ("헤드 하나로 합치면", one[0])):
    print(f"  {name}: " + "  ".join(f"{a:.3f}" for a in A[2]))
print("토큰 3 의 출력:", " ".join(f"{v:.3f}" for v in out[2]))


def theta(i, d):                                    # i = 0 … d/2 − 1 번째 짝의 각속도
    return BASE ** (-2 * i / d)


def sinus(pos, d):                                  # (sin, cos) 짝을 이어 붙인다
    return [f(pos * theta(i, d)) for i in range(d // 2) for f in (math.sin, math.cos)]


def rope(x, pos):                                   # 짝 (a, b) 를 각 pos·θ_i 만큼 돌린다
    y = []
    for i in range(len(x) // 2):
        a, b, w = x[2 * i], x[2 * i + 1], pos * theta(i, len(x))
        y += [a * math.cos(w) - b * math.sin(w), a * math.sin(w) + b * math.cos(w)]
    return y


W = [[[rng.gauss(0, 1) for _ in range(4)] for _ in range(4)] for _ in range(4)]
perm = [2, 0, 1]
XP = [X[p] for p in perm]
add, addP = ([[a + b for a, b in zip(x, sinus(t, 4))] for t, x in enumerate(M)] for M in (X, XP))
base = multihead(X, H, W)[1]
gap0 = far([base[p] for p in perm], multihead(XP, H, W)[1])
gap1 = far([multihead(add, H, W)[1][p] for p in perm], multihead(addP, H, W)[1])
print(f"토큰 순서를 섞었을 때 출력의 차이: 위치 정보 없음 {gap0:.1e}, 사인파를 더함 {gap1:.3f}")

q, k = [1.0, 0.5, -0.3, 0.8], [0.6, -1.0, 0.9, 0.2]
print("RoPE 내적 (행: 질의 위치 m, 열: 키 위치 n)")
table = [[dot(rope(q, m), rope(k, n)) for n in range(5)] for m in range(5)]
for m, row in enumerate(table):
    print(f"  m={m} " + " ".join(f"{v:+.4f}" for v in row))


def closed(delta):                                  # 회전하지 않고 차이 m − n 만으로 계산한 닫힌 식
    return sum((q[i] * k[i] + q[i + 1] * k[i + 1]) * math.cos(delta * theta(i // 2, 4))
               + (q[i] * k[i + 1] - q[i + 1] * k[i]) * math.sin(delta * theta(i // 2, 4)) for i in (0, 2))


far_apart = dot(rope(q, 1003), rope(k, 1001))
print(f"차이 2: (2,0) {table[2][0]:+.4f}, (1003,1001) {far_apart:+.4f}, 닫힌 식 {closed(2):+.4f}")

assert all(abs(table[m][n] - closed(m - n)) < 1e-12 for m in range(5) for n in range(5))
assert abs(far_apart - closed(2)) < 1e-9 and abs(table[2][0] - table[0][2]) > 0.1
assert gap0 < 1e-12 and gap1 > 0.1
assert maps[0][2][0] > maps[0][2][1] and maps[1][2][1] > maps[1][2][0]
assert all(abs(dot(rope(q, m), rope(q, m)) - dot(q, q)) < 1e-12 for m in range(50))
print("PASS 어텐션은 순서를 모르고, RoPE 내적은 상대 위치 m - n 에만 달린다")
