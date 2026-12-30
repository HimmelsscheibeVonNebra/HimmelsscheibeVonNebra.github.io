# 13주차 · 액터-크리틱과 GAE: 손 계산, λ에 따른 편향과 분산, 복도 학습 (동적 계획법으로 검산)
import math
import random

GAMMA, LAM, SLIP = 0.9, 0.8, 0.1
ENDS = {0: 0.7, 6: 1.0}              # 종료 칸에 들어갈 때의 보상. 나머지 이동의 보상은 0
STATES, ACTS = range(1, 6), (0, 1)   # 칸 1~5, 행동 0=왼쪽 1=오른쪽 (확률 SLIP 로 반대로 간다)
SEED, EPISODES, ALPHA, ALPHA_V, BETA = 1, 1500, 0.3, 0.1, 0.005
R, V_HAND = [0.0, 0.0, 1.0], [0.5, 0.6, 0.8, 0.0]    # 판서 예제: 세 걸음 뒤 종료
rng = random.Random(SEED)

def gae(rewards, values, lam):       # values 는 보상보다 하나 길고, 종료 상태의 값은 0
    adv, acc = [0.0] * len(rewards), 0.0
    for t in reversed(range(len(rewards))):
        acc = rewards[t] + GAMMA * values[t + 1] - values[t] + GAMMA * lam * acc
        adv[t] = acc
    return adv

def mixture(rewards, values, lam, t):   # 정의대로: n-단계 이점의 가중 평균 (남은 무게는 마지막 항에)
    N, total = len(rewards) - t, 0.0
    for n in range(1, N + 1):
        a_n = sum(GAMMA ** k * rewards[t + k] for k in range(n)) + GAMMA ** n * values[t + n] - values[t]
        total += (1 if n == N else 1 - lam) * lam ** (n - 1) * a_n
    return total

def moves(s, a):                     # (확률, 다음 칸, 보상)
    d = 1 if a else -1
    return [(p, n, ENDS.get(n, 0.0)) for p, n in ((1 - SLIP, s + d), (SLIP, s - d))]

def q(V, s, a):
    return sum(p * (r + GAMMA * V[n]) for p, n, r in moves(s, a))

def solve(backup):                   # 고정점까지 반복 (종료 칸의 값은 0)
    V = [0.0] * 7
    for _ in range(120):
        V = [backup(V, s) if s in STATES else 0.0 for s in range(7)]
    return V

def value_of(pi):                    # 정책의 정확한 가치
    return solve(lambda V, s: sum(pi[s][a] * q(V, s, a) for a in ACTS))

def episode(s, pi, first=None):
    S, A, Rw = [s], [], []
    while s in STATES:
        a = first if first is not None and not A else int(rng.random() < pi[s][1])
        s += 1 if (a == 1) != (rng.random() < SLIP) else -1
        S.append(s), A.append(a), Rw.append(ENDS.get(s, 0.0))
    return S, A, Rw

def softmax(h):
    e = [math.exp(x - max(h)) for x in h]
    return [x / sum(e) for x in e]

print("손 계산 예: r =", R, " V =", V_HAND)
for lam in (0.0, LAM, 1.0):
    a = gae(R, V_HAND, lam)
    print(f"  λ={lam:.1f}  GAE = " + "  ".join(f"{x:+.4f}" for x in a))
    assert all(abs(a[t] - mixture(R, V_HAND, lam, t)) < 1e-12 for t in range(3))

uniform, V_hat = {s: (0.5, 0.5) for s in STATES}, [0.0] + [0.2] * 5 + [0.0]   # 일부러 틀린 크리틱
V_pi, runs = value_of(uniform), [episode(3, uniform, 1) for _ in range(1000)]
truth, bias, sd = q(V_pi, 3, 1) - q(V_pi, 3, 0), [], []
print(f"틀린 크리틱으로 본 칸 3 의 A(오른쪽) − A(왼쪽), 참값 {truth:+.4f}\n   λ   기댓값    편향    Â(오른쪽)의 표준편차")
for lam in (0.0, 0.5, 0.8, 1.0):
    def later(D, s, a):              # E[δ + γλ·(다음 상태부터의 GAE)] 를 정확히 계산
        return q(V_hat, s, a) - V_hat[s] + GAMMA * lam * sum(p * D[n] for p, n, _ in moves(s, a))
    D = solve(lambda D, s: (later(D, s, 0) + later(D, s, 1)) / 2)
    xs = [gae(Rw, [V_hat[s] for s in S], lam)[0] for S, _, Rw in runs]
    m = sum(xs) / len(xs)
    sd.append(math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1)))
    bias.append(later(D, 3, 1) - later(D, 3, 0) - truth)
    print(f"  {lam:.1f}  {bias[-1] + truth:+.4f}  {round(bias[-1], 4) + 0:+.4f}   {sd[-1]:.4f}")
    assert abs(m - later(D, 3, 1)) < 4 * sd[-1] / math.sqrt(len(xs)) + 1e-9   # 표본 평균 ≈ 기댓값

theta, V = {s: [0.0, 0.0] for s in STATES}, [0.0] * 7
print("에피소드  평균 V^π(정확)  크리틱 최대 오차   π(오른쪽) 칸 1~5")
for ep in range(EPISODES + 1):
    pi = {s: softmax(theta[s]) for s in STATES}
    if ep in (0, 100, 500, EPISODES):
        U = value_of(pi)
        print(f"{ep:6d}     {sum(U) / 5:.4f}         {max(abs(U[s] - V[s]) for s in STATES):.4f}        "
              + " ".join(f"{pi[s][1]:.2f}" for s in STATES))
    S, A, Rw = episode(rng.choice(STATES), pi)
    adv = gae(Rw, [V[s] for s in S], LAM)
    for s, a, x, target in zip(S, A, adv, [x + V[s] for x, s in zip(adv, S)]):   # λ-이득 = GAE + V
        now = softmax(theta[s])
        H = -sum(p * math.log(p) for p in now)
        for b in ACTS:               # 액터: A·∇ln π + β·∇H
            theta[s][b] += ALPHA * (x * ((b == a) - now[b]) - BETA * now[b] * (math.log(now[b]) + H))
        V[s] += ALPHA_V * (target - V[s])                    # 크리틱
V_star = solve(lambda V, s: max(q(V, s, 0), q(V, s, 1)))
best = [int(q(V_star, s, 1) > q(V_star, s, 0)) for s in STATES]
learned, gap = [int(pi[s][1] > 0.5) for s in STATES], (sum(V_star) - sum(U)) / 5
print("V* (가치 반복):", " ".join(f"{V_star[s]:.4f}" for s in STATES), f" 평균 {sum(V_star) / 5:.4f}")
print("최적 행동(1=오른쪽):", best, " 배운 행동:", learned)
assert abs(bias[-1]) < 1e-9 and abs(bias[0]) > abs(bias[1]) > abs(bias[2]) and sd == sorted(sd)
assert best == learned and 0 <= gap < 0.02
print(f"PASS GAE 는 n-단계 이점의 가중 평균이고, 배운 정책의 가치는 최적보다 {gap:.4f} 낮다")
