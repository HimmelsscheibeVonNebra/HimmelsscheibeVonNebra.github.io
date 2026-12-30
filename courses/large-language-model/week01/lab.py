# 1주차 · n-그램 언어 모형: 개수 세기, 평활, 교차 엔트로피와 퍼플렉시티
import math
from collections import Counter, defaultdict

TRAIN = ["나는 밥을 먹는다", "나는 밥을 먹는다", "나는 책을 읽는다",
         "나는 물을 마신다", "너는 밥을 먹는다", "너는 책을 읽는다"]
TEST = ["너는 물을 마신다", "나는 책을 읽는다"]
KS = [0.01, 0.1, 0.5, 1.0, 10.0]     # 더하기-k 평활의 k 후보
LAM = 0.8                            # 보간에서 바이그램이 갖는 몫
BOS, EOS = "<s>", "</s>"


def grams(sentences, n=2):           # (문맥 = 앞 n-1개, 다음 토큰)을 차례로 낸다
    for s in sentences:
        toks = [BOS] * (n - 1) + s.split() + [EOS]
        for i in range(n - 1, len(toks)):
            yield " ".join(toks[i - n + 1:i]), toks[i]


def count(n):
    table = defaultdict(Counter)
    for h, w in grams(TRAIN, n):
        table[h][w] += 1
    return table


big, uni = count(2), count(1)[""]
VOCAB = sorted(uni)                  # 예측 대상: </s>는 들어가고 <s>는 들어가지 않는다
V, N = len(VOCAB), sum(uni.values())


def p_addk(k, table=big):            # k = 0 이면 최대우도 추정(개수의 비율)
    return lambda h, w: (table[h][w] + k) / (sum(table[h].values()) + k * V)


def p_mix(h, w):
    return LAM * p_addk(0)(h, w) + (1 - LAM) * uni[w] / N


def loss(p, sentences, n=2):         # 토큰당 교차 엔트로피(nat). 확률 0 이 하나라도 있으면 무한대
    ps = [p(h, w) for h, w in grams(sentences, n)]
    return math.inf if min(ps) == 0 else -sum(map(math.log, ps)) / len(ps)


print(f"예측할 토큰 N = {N}, 어휘 V = {V}: {' '.join(VOCAB)}")
print("문맥별 개수와 최대우도 확률")
for h, c in big.items():
    print(f"  {h} → " + ", ".join(f"{w} {x}/{sum(c.values())}" for w, x in c.most_common()))
mle = p_addk(0)
for s in TRAIN[:1] + TEST[:1]:
    steps = [mle(h, w) for h, w in grams([s])]
    print(f"P({s}) = " + " × ".join(f"{q:.3f}" for q in steps) + f" = {math.prod(steps):.4f}")

print("학습 손실  학습 PPL  시험 손실  시험 PPL   모형")
rows = [(f"바이그램 k={k}", p_addk(k), 2) for k in [0] + KS] + [(f"보간 λ={LAM}", p_mix, 2)]
rows += [(f"{n}-그램 k=0.1 (문맥 {len(count(n))}가지)", p_addk(0.1, count(n)), n) for n in (1, 2, 3, 4)]
for name, p, n in rows:
    a, b = loss(p, TRAIN, n), loss(p, TEST, n)
    print(f"{a:9.4f} {math.exp(a):9.3f} {b:10.4f} {math.exp(b):9.3f}   {name}")

# 검산 1: 모든 문장의 확률을 더하면 1 (이 바이그램에는 순환이 없어 문장 수가 유한하다)
def total(h):
    return 1.0 if h == EOS else sum(mle(h, w) * total(w) for w in list(big[h]))
# 검산 2: "나는" 다음의 확률 세 개를 1/20 간격으로 전부 시험해 가능도가 가장 큰 것을 찾는다
nxt = sorted(big["나는"])
grid = [(i / 20, j / 20, (20 - i - j) / 20) for i in range(1, 19) for j in range(1, 20 - i)]
best = max(grid, key=lambda q: sum(big["나는"][w] * math.log(x) for w, x in zip(nxt, q)))
print(f"격자 {len(grid)}점의 최적:", dict(zip(nxt, best)))
# 검산 3: 학습 손실의 바닥 = 문맥별 엔트로피의 가중 평균
H = -sum(x / N * math.log(x / sum(c.values())) for c in big.values() for x in c.values() if x)
print(f"조건부 엔트로피 {H:.4f} = 바이그램 k=0 의 학습 손실 {loss(mle, TRAIN):.4f}")

assert abs(total(BOS) - 1) < 1e-12 and abs(H - loss(mle, TRAIN)) < 1e-12
assert all(abs(x - mle("나는", w)) < 1e-12 for w, x in zip(nxt, best))
unseen = [g for g in grams(TEST) if g not in set(grams(TRAIN))]
assert (loss(mle, TEST) == math.inf) == bool(unseen)
assert all(abs(sum(p(h, w) for w in VOCAB) - 1) < 1e-12 for _, p, n in rows[:7] for h in list(big))
assert all(loss(p, TRAIN) >= H - 1e-12 for _, p, n in rows[:7])
print(f"PASS 개수의 비율이 학습 가능도를 최대로 하고, 그 퍼플렉시티는 exp({H:.4f}) = {math.exp(H):.3f}")
