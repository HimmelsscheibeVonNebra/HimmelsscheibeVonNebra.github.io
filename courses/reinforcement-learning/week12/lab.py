# 12주차 · 정책 경사와 REINFORCE: 정책의 기울기를 네 가지로 구해 맞추고 학습한다
import math
import random

N, START, GAMMA, SLIP = 4, 1, 0.9, 0.1          # 복도 0..3. 확률 SLIP 으로 반대쪽으로 미끄러진다
LEFT_R, RIGHT_R = 0.5, 1.0                      # 왼쪽 끝 밖, 오른쪽 끝 밖으로 나갈 때의 보상. 둘 다 종료
THETA = [-0.3, 0.3, 0.5, -0.5]                  # 상태마다 오른쪽의 파라미터. 왼쪽의 파라미터는 0 으로 고정
SAMPLES, EPISODES, ETA, ETA_V, SEED = 2000, 600, 0.3, 0.1, 1

def right(x):                                   # 두 행동의 소프트맥스: e^θ / (e^0 + e^θ)
    return 1 / (1 + math.exp(-x))

def land(s, d):                                 # (보상, 다음 상태). 끝나면 다음 상태는 None
    s2 = s + d
    return (LEFT_R, None) if s2 < 0 else (RIGHT_R, None) if s2 >= N else (0.0, s2)

def q_values(v):                                # 한 걸음 앞을 본 Q(s, 왼쪽), Q(s, 오른쪽)
    look = [[r + (GAMMA * v[s2] if s2 is not None else 0.0) for r, s2 in (land(s, -1), land(s, 1))] for s in range(N)]
    return [[(1 - SLIP) * lo + SLIP * hi, (1 - SLIP) * hi + SLIP * lo] for lo, hi in look]

def value(theta):                               # 벨만 방정식을 되풀이해 푼다. theta 가 None 이면 V*
    v, change = [0.0] * N, 1.0
    while change > 1e-13:
        new = [max(q) if theta is None else q[0] + right(theta[s]) * (q[1] - q[0]) for s, q in enumerate(q_values(v))]
        v, change = new, max(abs(x - y) for x, y in zip(new, v))
    return v

def theorem(theta, v):                          # Σ_s d(s) Σ_a ∇π(a|s)·Q(s, a),  d(s) = Σ_t γ^t·P(s_t = s)
    d, now = [0.0] * N, [float(s == START) for s in range(N)]
    while sum(now) > 1e-13:
        d, nxt = [x + y for x, y in zip(d, now)], [0.0] * N
        for s in range(N):
            go = right(theta[s]) * (1 - SLIP) + (1 - right(theta[s])) * SLIP                # 실제로 오른쪽으로 갈 확률
            for s2, prob in ((s - 1, 1 - go), (s + 1, go)):
                if 0 <= s2 < N:
                    nxt[s2] += GAMMA * now[s] * prob
        now = nxt
    return [d[s] * right(x) * (1 - right(x)) * (q[1] - q[0]) for s, (x, q) in enumerate(zip(theta, q_values(v)))]

def episode(rng, theta):                        # [(s, a, r')],  a 는 오른쪽이면 1
    s, path = START, []
    while s is not None:
        a = int(rng.random() < right(theta[s]))
        r, s2 = land(s, 2 * (a ^ (rng.random() < SLIP)) - 1)
        path.append((s, a, r))
        s = s2
    return path

def reinforce(path, theta, base):               # Σ_t γ^t·(G_t - b(s_t))·∇ln π(a_t|s_t) 와 (s_t, G_t) 목록
    grad, ret, returns = [0.0] * N, 0.0, []
    for t in range(len(path) - 1, -1, -1):
        s, a, r = path[t]
        ret = r + GAMMA * ret
        grad[s] += GAMMA ** t * (ret - base[s]) * (a - right(theta[s]))                      # ∂ln π/∂θ = [오른쪽] - π(오른쪽)
        returns.append((s, ret))
    return grad, returns

v, v_star = value(THETA), value(None)
exact, numeric = theorem(THETA, v), []
for s in range(N):
    up, down = ([x + e * (i == s) for i, x in enumerate(THETA)] for e in (1e-5, -1e-5))
    numeric.append((value(up)[START] - value(down)[START]) / 2e-5)
print("상태별 기울기 ∂V(출발점)/∂θ (상태 0..3)")
print("  정책 경사 정리 " + " ".join(f"{g:+.4f}" for g in exact) + "\n  수치 미분      " + " ".join(f"{g:+.4f}" for g in numeric))
rng, spread, worst = random.Random(SEED), [], 0.0
paths = [episode(rng, THETA) for _ in range(SAMPLES)]
for name, base in (("기준선 0", [0.0] * N), ("기준선 V", v)):                               # 같은 에피소드로 두 추정을 비교
    gs = [reinforce(path, THETA, base)[0] for path in paths]
    mean = [sum(g[s] for g in gs) / SAMPLES for s in range(N)]
    var = [sum((g[s] - mean[s]) ** 2 for g in gs) / SAMPLES for s in range(N)]
    worst = max([worst] + [abs(m - e) / (x / SAMPLES) ** 0.5 for m, e, x in zip(mean, exact, var)])
    spread.append(sum(var))
    print(f"  표본, {name} " + " ".join(f"{m:+.4f}" for m in mean) + f"   분산의 합 {sum(var):.4f}")
print(f"  표본 평균과 정확한 값의 차이는 가장 커도 표준오차의 {worst:.1f}배")

theta, w = [0.0] * N, [0.0] * N                 # 학습: 기준선 w 도 이득의 평균으로 함께 배운다
print("에피소드 | V(출발점) | 오른쪽을 고를 확률 (상태 0..3)")
for ep in range(EPISODES + 1):
    if ep in (0, 50, 100, 300, EPISODES):
        print(f"{ep:8d} | {value(theta)[START]:9.4f} | " + " ".join(f"{right(x):.2f}" for x in theta))
    grad, returns = reinforce(episode(rng, theta), theta, w)
    theta = [x + ETA * g for x, g in zip(theta, grad)]
    for s, ret in returns:
        w[s] += ETA_V * (ret - w[s])
final = value(theta)[START]
print(f"동적 계획법의 V*(출발점) = {v_star[START]:.4f}")

assert max(abs(x - y) for x, y in zip(exact, numeric)) < 1e-8
assert worst < 3.5 and spread[1] < spread[0] / 3
assert 0.95 * v_star[START] < final <= v_star[START]
print(f"PASS 정리와 수치 미분이 같고, 기준선은 분산을 {spread[0] / spread[1]:.1f}배 줄이며, 학습한 가치는 {final:.4f}")
