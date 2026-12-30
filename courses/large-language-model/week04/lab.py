# 4주차 · 스케일드 내적 셀프 어텐션: 손계산 예, 인과 마스크, 순열 등변성, √d_k 의 효과
import math
import random
from itertools import permutations

TOKENS = ["나는", "책을", "어제", "읽었다"]
X = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0]]       # 토큰 벡터 (T = 4, d = 3)
WQ = [[1, 0, 1, 0], [2, 2, 0, 0], [0, 0, 0, 2]]        # d × d_k (d_k = 4 라서 √d_k = 2)
WK = [[-1, 0, 1, 0], [2, 1, 0, 0], [1, 0, 0, 1]]
WV = [[4, 0], [0, 8], [2, 2]]                          # d × d_v
DIMS, TRIALS, KEYS, SEED = [4, 16, 64], 150, 8, 5      # √d_k 실험: 키 8개, 성분은 평균 0, 분산 1


def matmul(A, B):
    return [[sum(a * b for a, b in zip(row, col)) for col in zip(*B)] for row in A]


def softmax(s):
    m = max(s)
    e = [math.exp(v - m) for v in s]
    return [v / sum(e) for v in e]


def attention(X, causal, scale=True):                  # 돌려주는 값: 점수, 가중치, 출력 (모두 T행)
    Q, K, V = matmul(X, WQ), matmul(X, WK), matmul(X, WV)
    root = math.sqrt(len(WK[0])) if scale else 1.0
    S = [[s / root for s in row] for row in matmul(Q, list(zip(*K)))]
    if causal:                                         # i 행에서 j > i 인 칸은 소프트맥스 전에 −∞
        S = [[s if j <= i else -math.inf for j, s in enumerate(row)] for i, row in enumerate(S)]
    A = [softmax(row) for row in S]
    return S, A, matmul(A, V)


def far(A, B):                                         # 두 행렬의 성분 차이의 최댓값
    return max(abs(a - b) for r, s in zip(A, B) for a, b in zip(r, s))


for name, M in (("q", WQ), ("k", WK), ("v", WV)):
    print(f"{name}: " + "  ".join(f"{t} {row}" for t, row in zip(TOKENS, matmul(X, M))))
for causal in (False, True):
    S, A, Y = attention(X, causal)
    print("인과 마스크 " + ("있음" if causal else "없음") + ": 점수 | 가중치 | 출력")
    for t, s, a, y in zip(TOKENS, S, A, Y):
        print(f"  {t}\t" + " ".join(f"{v:4.1f}" for v in s) + " | " + " ".join(f"{v:.3f}" for v in a)
              + " | " + " ".join(f"{v:.3f}" for v in y))

prefix = [attention(X[:i + 1], False)[2][i] for i in range(4)]     # 검산: 앞부분만 잘라 마스크 없이 계산
print(f"앞부분만 넣고 계산한 출력과 마스크 출력의 차이: {far(prefix, Y):.1e}")

free, masked, last = 0.0, 0.0, 0.0
for p in permutations(range(4)):                       # 24가지 순서에서 "섞고 계산" 과 "계산하고 섞기" 를 비교
    PX = [X[i] for i in p]
    free = max(free, far(attention(PX, False)[2], [attention(X, False)[2][i] for i in p]))
    masked = max(masked, far(attention(PX, True)[2], [Y[i] for i in p]))
    if p[3] == 3:
        last = max(last, far(attention(PX, True)[2][3:], Y[3:]))
print(f"순열 등변성의 오차: 마스크 없음 {free:.1e}, 있음 {masked:.3f}, 있음(앞 셋만 섞은 마지막 토큰) {last:.1e}")

rng, table = random.Random(SEED), {}
print("d_k   q·k 의 분산   최대 가중치(그대로/나눔)   1 − Σp² (그대로/나눔)")
for d in DIMS:
    dots, stats = [], [0.0] * 4
    for _ in range(TRIALS):
        q = [rng.gauss(0, 1) for _ in range(d)]
        s = [sum(a * rng.gauss(0, 1) for a in q) for _ in range(KEYS)]
        dots += s
        raw, scaled = softmax(s), softmax([v / math.sqrt(d) for v in s])
        for k, v in enumerate((max(raw), max(scaled), 1 - sum(p * p for p in raw), 1 - sum(p * p for p in scaled))):
            stats[k] += v / TRIALS
    mean = sum(dots) / len(dots)
    table[d] = (sum((v - mean) ** 2 for v in dots) / len(dots), *stats)
    print(f"{d:3d} {table[d][0]:12.1f} {stats[0]:12.3f} / {stats[1]:.3f} {stats[2]:18.3f} / {stats[3]:.3f}")

assert far(prefix, Y) < 1e-12 and free < 1e-12 and last < 1e-12 and masked > 0.1
assert all(abs(sum(row) - 1) < 1e-12 for row in A) and all(A[i][j] == 0 for i in range(4) for j in range(i + 1, 4))
assert all(0.7 * d < table[d][0] < 1.3 * d for d in DIMS)          # 분산은 d_k 근처 (표본 1200개, 시드 고정)
print("PASS 마스크는 앞부분만 본 계산과 같고, 마스크 없는 어텐션은 순서를 모르며, q·k 의 분산은 d_k 를 따른다")
