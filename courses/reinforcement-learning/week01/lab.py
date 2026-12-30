# 1주차 · 강화학습이란: 짧은 복도에서 정책별 이득과 할인
import random
from fractions import Fraction as F
from itertools import product

# 칸 0 1 2 3 4 5. 0 과 5 는 출구(종료 상태), 출발은 2.
LEFT_EXIT, RIGHT_EXIT = 3, 5             # 출구에 들어갈 때의 보상. 그 밖의 걸음은 0
GAMMA, START, N = F(9, 10), 2, 5
GAMMAS = [F(3, 10), F(6, 10), GAMMA, F(99, 100)]
EXTRAS = [0, -1, 1]                      # 걸음마다 똑같이 더해 볼 보상
SEED, EPISODES = 1, 3000

def step(s, a, extra=0):                 # 환경: (상태, 행동) → (다음 상태, 보상, 끝났는가)
    s2 = s + a
    r = extra + (LEFT_EXIT if s2 == 0 else RIGHT_EXIT if s2 == N else 0)
    return s2, r, s2 in (0, N)

def episode(p_right, rng):               # p_right[s] = 상태 s 에서 오른쪽으로 갈 확률
    s, done, path, rewards = START, False, [START], []
    while not done:
        a = 1 if rng.random() < p_right[s] else -1
        s, r, done = step(s, a)
        path.append(s)
        rewards.append(r)
    return path, rewards

def returns(rewards, gamma):             # 뒤에서부터 G_t = r_(t+1) + γ·G_(t+1)
    g, out = 0, []
    for r in reversed(rewards):
        g = r + gamma * g
        out.append(g)
    return out[::-1]

def exact(p_right, gamma, extra=0):      # 기대 이득의 연립방정식을 가우스 소거로 푼다 (상태 1..4)
    m = [[F(int(i == j)) for j in range(N - 1)] + [F(0)] for i in range(N - 1)]
    for s in range(1, N):
        for a, p in ((1, F(p_right[s])), (-1, 1 - F(p_right[s]))):
            s2, r, done = step(s, a, extra)
            m[s - 1][-1] += p * r
            if not done:
                m[s - 1][s2 - 1] -= gamma * p
    for c in range(N - 1):
        k = next(i for i in range(c, N - 1) if m[i][c] != 0)
        m[c], m[k] = m[k], m[c]
        m[c] = [x / m[c][c] for x in m[c]]
        for i in range(N - 1):
            if i != c:
                m[i] = [x - m[i][c] * y for x, y in zip(m[i], m[c])]
    return [None] + [row[-1] for row in m]

rng = random.Random(SEED)
ALWAYS_L, ALWAYS_R, COIN = [F(0)] * N, [F(1)] * N, [F(1, 2)] * N
path, rewards = episode(ALWAYS_R, rng)
gs = returns(rewards, GAMMA)
print("오른쪽만: 경로", path, "보상", rewards, "이득", [float(g) for g in gs])
assert gs[0] == sum(GAMMA ** k * r for k, r in enumerate(rewards))   # 재귀식 = 정의대로 더한 값

print("  γ    왼쪽만  오른쪽만  동전 던지기   (출발 칸의 기대 이득)")
for g in GAMMAS:
    print(f"{float(g):5.2f}" + "".join(f"{float(exact(p, g)[START]):9.4f}" for p in (ALWAYS_L, ALWAYS_R, COIN)))
assert exact(ALWAYS_R, GAMMA)[START] == gs[0]

coin = exact(COIN, GAMMA)[START]
xs = [float(returns(episode(COIN, rng)[1], GAMMA)[0]) for _ in range(EPISODES)]
mean = sum(xs) / EPISODES
se = (sum((x - mean) ** 2 for x in xs) / (EPISODES - 1) / EPISODES) ** 0.5
print(f"동전 던지기: 정확한 값 {float(coin):.4f}, 에피소드 {EPISODES}개 평균 {mean:.4f} (표준오차 {se:.4f})")
assert abs(mean - float(coin)) < 4 * se

def best(extra):                         # 결정적 정책 2⁴ = 16개를 모두 풀어 가치의 합이 가장 큰 것
    def value(dirs):
        return exact([0] + list(dirs), GAMMA, extra)
    top = max(product((0, 1), repeat=N - 1), key=lambda dirs: sum(value(dirs)[1:]))
    return "".join("←→"[d] for d in top), value(top)[START]

for extra in EXTRAS:
    arrows, v = best(extra)
    print(f"보상에 {float(extra):+.1f}: 칸 1~4 의 최선 {arrows}, 출발 칸의 이득 {float(v):.4f}")
assert best(0)[1] == max(exact(ALWAYS_L, GAMMA)[START], exact(ALWAYS_R, GAMMA)[START])
assert best(1)[1] == 1 / (1 - GAMMA)     # 출구를 피해 영원히 왕복하면 1/(1 − γ)
print(f"PASS 이득의 재귀식과 정의가 같고, 보상에 1 을 더하면 최선의 정책이 바뀐다 (γ = {float(GAMMA)})")
