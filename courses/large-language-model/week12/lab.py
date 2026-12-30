# 12주차 · 선호 학습: 브래들리-테리 보상 추정, KL 벌점의 최적해, DPO
import math
import random

NAMES = ["정확·간결", "정확·장황", "모른다고 함", "그럴듯한 오답"]   # 한 프롬프트의 응답 네 개
TRUE_R = [1.5, 0.5, 0.0, -2.0]            # 비교를 만드는 참 보상 (평균 0)
REF = [0.1, 0.4, 0.1, 0.4]                # 기준 정책 π_ref
BETA = 1.0                                # KL 벌점의 세기
SEED, N = 12, 300                         # 쌍마다 비교 횟수
K = len(NAMES)
PAIRS = [(i, j) for i in range(K) for j in range(i + 1, K)]


def sig(u):
    return 1 / (1 + math.exp(-u))


def softmax(z):
    e = [math.exp(v - max(z)) for v in z]
    return [v / sum(e) for v in e]


def nll(r):                               # 브래들리-테리의 음의 로그가능도 (비교 하나당)
    return -sum(wins[i, j] * math.log(sig(r[i] - r[j])) + wins[j, i] * math.log(sig(r[j] - r[i]))
                for i, j in PAIRS) / (N * len(PAIRS))


rng = random.Random(SEED)
wins = {}
for i, j in PAIRS:                        # i 가 j 를 이길 확률 = σ(r_i − r_j)
    wins[i, j] = sum(rng.random() < sig(TRUE_R[i] - TRUE_R[j]) for _ in range(N))
    wins[j, i] = N - wins[i, j]
r = [0.0] * K
for _ in range(300):                      # 경사 상승: (실제 승수 − 기대 승수)
    g = [sum(wins[i, j] - N * sig(r[i] - r[j]) for j in range(K) if j != i) for i in range(K)]
    r = [a + b / N for a, b in zip(r, g)]
shifted = [v + 5 for v in r]
print("응답            참 보상   추정 보상")
for name, a, b in zip(NAMES, TRUE_R, r):
    print(f"{name:<12} {a:8.2f} {b:9.3f}")
print(f"손실 {nll(r):.6f}, 모든 보상에 5를 더한 손실 {nll(shifted):.6f}")
assert max(map(abs, g)) < 1e-6 and abs(nll(r) - nll(shifted)) < 1e-12
assert max(abs(a - b) for a, b in zip(r, TRUE_R)) < 0.4 * math.sqrt(300 / N)    # 표준 오차는 1/√N 에 비례


def objective(pi):                        # J(π) = E_π[r] − β·KL(π‖π_ref)
    return sum(p * v for p, v in zip(pi, r)) - BETA * sum(p * math.log(p / q) for p, q in zip(pi, REF))


weights = [q * math.exp(v / BETA) for q, v in zip(REF, r)]
best = [w / sum(weights) for w in weights]                # 닫힌 해 π* = π_ref·exp(r/β)/Z
log_z = math.log(sum(weights))
print(f"\nJ(π_ref) {objective(REF):.4f}, J(π*) {objective(best):.4f}, β·ln Z {BETA * log_z:.4f}")
assert abs(objective(best) - BETA * log_z) < 1e-12
for _ in range(200):                      # 아무 정책이나 뽑아도 J = β·ln Z − β·KL(π‖π*) 이다
    pi = softmax([rng.gauss(0, 1.5) for _ in range(K)])
    kl = sum(p * math.log(p / q) for p, q in zip(pi, best))
    assert abs(objective(pi) - BETA * (log_z - kl)) < 1e-12


def dpo(theta):                           # 손실 −ln σ(u), u = β[ln π/π_ref (이긴 쪽) − ln π/π_ref (진 쪽)]
    pi, loss, grad = softmax(theta), 0.0, [0.0] * K
    h = [BETA * math.log(p / q) for p, q in zip(pi, REF)]
    for i, j in PAIRS:                    # 비교를 모두 모은 기대값. 승률은 추정한 r 로 준다
        for w, l, prob in ((i, j, sig(r[i] - r[j])), (j, i, sig(r[j] - r[i]))):
            u = h[w] - h[l]
            loss -= prob * math.log(sig(u)) / len(PAIRS)
            grad[w] -= prob * (1 - sig(u)) * BETA / len(PAIRS)    # ln Z_θ 는 두 항에서 상쇄된다
            grad[l] += prob * (1 - sig(u)) * BETA / len(PAIRS)
    return loss, grad


theta = [math.log(q) for q in REF]        # 기준 정책에서 출발
print("단계   DPO 손실   정책")
for step in range(401):
    loss, grad = dpo(theta)
    if step in (0, 10, 50, 400):
        print(f"{step:4d} {loss:10.5f}   " + " ".join(f"{p:.4f}" for p in softmax(theta)))
    theta = [t - 2.0 / BETA ** 2 * d for t, d in zip(theta, grad)]
print("닫힌 해 π*          " + " ".join(f"{p:.4f}" for p in best))
gap = max(abs(a - b) for a, b in zip(softmax(theta), best))
assert gap < 1e-6
print(f"PASS DPO 의 해와 닫힌 식의 최대 차이 {gap:.1e}")
