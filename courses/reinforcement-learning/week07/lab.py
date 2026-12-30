# 7주차 · SARSA 와 Q-학습: 절벽 걷기에서 경로와 보상을 비교하고, 최대화 편향을 전수 계산한다
import itertools
import random

ROWS, COLS = 4, 8                    # 맨 아랫줄 가운데가 절벽, 왼쪽 아래 S 에서 오른쪽 아래 G 까지
ALPHA, EPS, GAMMA = 0.5, 0.1, 1.0
EPISODES, SEEDS = 300, (1, 2, 3)
P_PLUS = (0.5, 0.5, 0.5)             # 최대화 편향: 행동마다 보상 +1 의 확률 (나머지는 −1)
MOVES, ARROW = ((-1, 0), (0, 1), (1, 0), (0, -1)), "↑→↓←"
S, G = (ROWS - 1, 0), (ROWS - 1, COLS - 1)
STATES = [(r, c) for r in range(ROWS) for c in range(COLS) if r < ROWS - 1 or c == 0]


def step(s, a):                      # 절벽에 떨어지면 보상 −100 을 받고 S 로 돌아간다
    r, c = min(max(s[0] + MOVES[a][0], 0), ROWS - 1), min(max(s[1] + MOVES[a][1], 0), COLS - 1)
    return (S, -100) if r == ROWS - 1 and 0 < c < COLS - 1 else ((r, c), -1)


NEXT = {(s, a): step(s, a) for s in STATES for a in range(4)}


def learn(method, seed):
    rng = random.Random(seed)
    q = {s: [0.0] * 4 for s in STATES + [G]}

    def choose(s):                   # ε-탐욕
        return rng.randrange(4) if rng.random() < EPS else q[s].index(max(q[s]))

    totals = []
    for _ in range(EPISODES):
        s, a, total = S, choose(S), 0
        while s != G:
            nxt, r = NEXT[s, a]
            b = choose(nxt)
            if method == "SARSA":
                target = q[nxt][b]
            elif method == "Q-학습":
                target = max(q[nxt])
            else:                    # 기대 SARSA: ε-탐욕 정책의 기댓값
                target = (1 - EPS) * max(q[nxt]) + EPS * sum(q[nxt]) / 4
            q[s][a] += ALPHA * (r + GAMMA * target - q[s][a])
            s, a, total = nxt, b, total + r
        totals.append(total)
    return q, sum(totals[-100:]) / 100


def greedy_path(q):
    s, path = S, []
    while s != G and len(path) < 40:
        a = q[s].index(max(q[s]))
        path.append((s, a))
        s = NEXT[s, a][0]
    return path


best = {s: 0.0 for s in STATES + [G]}                         # 가치 반복으로 구한 정답
for _ in range(20):
    for s in STATES:
        best[s] = max(r + GAMMA * best[n] for n, r in (NEXT[s, a] for a in range(4)))
print(f"최적 가치 V*(S) = {best[S]:.0f}")
print("방법          시드  탐욕 경로 길이  위로 오른 칸 수  마지막 100회 평균 보상")
online, lengths = {}, {}
for method in ("SARSA", "Q-학습", "기대 SARSA"):
    for seed in SEEDS:
        q, reward = learn(method, seed)
        path = greedy_path(q)
        online.setdefault(method, []).append(reward)
        lengths.setdefault(method, []).append(len(path))
        print(f"{method:10s} {seed:4d} {len(path):12d} {ROWS - 1 - min(s[0] for s, _ in path):16d} {reward:18.2f}")
        if seed == SEEDS[0]:
            mark = {s: ARROW[a] for s, a in path}
            for r in range(ROWS):
                print("    " + " ".join("G" if (r, c) == G else mark.get((r, c), "." if (r, c) in q else "#") for c in range(COLS)))


def max_bias(p_plus):                # 행동마다 보상 두 번: 한 표(두 번의 평균)와 두 표(한 번씩)를 전수 계산
    single = double = 0.0
    for draw in itertools.product((1, -1), repeat=2 * len(p_plus)):
        prob = 1.0
        for k, x in enumerate(draw):
            p = p_plus[k // 2]
            prob *= p if x > 0 else 1 - p
        first, second = draw[0::2], draw[1::2]
        single += prob * max((x + y) / 2 for x, y in zip(first, second))
        top = [k for k, x in enumerate(first) if x == max(first)]
        double += prob * sum(second[k] for k in top) / len(top)   # 고르는 표와 재는 표를 나눈다
    return max(2 * p - 1 for p in p_plus), single, double


truth, single, double = max_bias(P_PLUS)
print(f"최대화 편향: 참 최댓값 {truth:+.4f}, 한 표의 최댓값 {single:+.4f}, 두 표 {round(double, 9) + 0.0:+.4f}")

assert best[S] == -(COLS + 1) and all(n == COLS + 1 for n in lengths["Q-학습"])
assert all(COLS + 1 < n < 40 for n in lengths["SARSA"])
assert sum(online["SARSA"]) > sum(online["Q-학습"])
assert single > truth + 0.1 and double < truth + 1e-12
print("PASS Q-학습은 최단 경로를 배우고, SARSA 는 돌아가지만 학습 중 보상이 더 크다")
