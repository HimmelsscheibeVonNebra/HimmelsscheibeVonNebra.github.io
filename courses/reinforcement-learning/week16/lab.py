# 16주차 · 종합: 미끄러운 격자에서 네 알고리즘을 같은 상호작용 횟수와 같은 시드로 비교하고 신뢰구간을 낸다
import math
import random

MAP = ["....", ".#..", "..X.", "S..G"]     # S 출발, G 보상 +1 종료, X 보상 −1 종료, # 벽
GAMMA, SLIP, STEP_COST = 0.95, 0.2, -0.02   # 확률 SLIP 로 옆으로(양쪽 반반) 미끄러진다
STEPS, SEEDS = 1500, range(1, 9)
ALPHA, EPS, PLAN = 0.1, 0.2, 5
ALPHA_PI, ALPHA_V, LAM = 0.4, 0.2, 0.9
T_95 = 2.365                                # 자유도 7 인 t 분포의 97.5% 점
DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
CELL = {(r, c): ch for r, row in enumerate(MAP) for c, ch in enumerate(row) if ch != "#"}
IDS = {pos: i for i, pos in enumerate(CELL)}
KIND, N = list(CELL.values()), len(CELL)
START, LIVE = KIND.index("S"), [i for i in range(N) if KIND[i] not in "GX"]
def moves(pos, a):                          # (확률, 다음 칸, 보상)
    out = []
    for p, b in ((1 - SLIP, a), (SLIP / 2, (a + 1) % 4), (SLIP / 2, (a + 3) % 4)):
        to = (pos[0] + DIRS[b][0], pos[1] + DIRS[b][1])
        n = IDS.get(to, IDS[pos])
        out.append((p, n, STEP_COST + {"G": 1.0, "X": -1.0}.get(KIND[n], 0.0)))
    return out
P = [[moves(pos, a) for a in range(4)] for pos in CELL]
def q(V, s, a):
    return sum(p * (r + GAMMA * V[n]) for p, n, r in P[s][a])
def solve(backup):                          # 값이 더 변하지 않을 때까지
    V, gap = [0.0] * N, 1.0
    while gap > 1e-7:
        gap = 0.0
        for s in LIVE:
            new = backup(V, s)
            gap, V[s] = max(gap, abs(new - V[s])), new
    return V
def step(s, a, rng):
    u = rng.random()
    k = 0 if u < 1 - SLIP else 1 if u < 1 - SLIP / 2 else 2
    return P[s][a][k][1:]
def value_based(kind, rng):                 # Q-학습, SARSA, Dyna-Q
    Q, model, s = [[0.0] * 4 for _ in range(N)], {}, START
    pick = lambda s: rng.randrange(4) if rng.random() < EPS else max(range(4), key=lambda a: (Q[s][a], rng.random()))
    a = pick(s)
    for _ in range(STEPS):
        n, r = step(s, a, rng)
        b = pick(n)
        Q[s][a] += ALPHA * (r + GAMMA * (Q[n][b] if kind == "SARSA" else max(Q[n])) - Q[s][a])
        if kind == "Dyna-Q":
            model[s, a] = (n, r)            # 마지막으로 본 결과만 기억하는 모형
            for x, y in rng.choices(list(model), k=PLAN):
                m, w = model[x, y]
                Q[x][y] += ALPHA * (w + GAMMA * max(Q[m]) - Q[x][y])
        s, a = (n, b) if n in LIVE else (START, pick(START))
    return Q
def actor_critic(rng):                      # 에피소드마다 GAE 로 갱신
    H, V, s, path = [[0.0] * 4 for _ in range(N)], [0.0] * N, START, []
    for _ in range(STEPS):
        e = [math.exp(h - max(H[s])) for h in H[s]]
        a = rng.choices(range(4), e)[0]
        n, r = step(s, a, rng)
        path.append((s, a, [x / sum(e) for x in e], r + GAMMA * V[n] - V[s]))
        s = n
        if n not in LIVE:
            acc = 0.0
            for x, y, pi, delta in reversed(path):
                acc = delta + GAMMA * LAM * acc
                V[x] += ALPHA_V * acc
                for b in range(4):
                    H[x][b] += ALPHA_PI * acc * ((b == y) - pi[b])
            s, path = START, []
    return H
def summary(xs):                            # 평균, 표준편차, 95% 신뢰구간의 반폭
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    return m, sd, T_95 * sd / math.sqrt(len(xs))

best = solve(lambda V, s: max(q(V, s, a) for a in range(4)))
opt = [max(range(4), key=lambda a: q(best, s, a)) for s in range(N)]
print(f"상태 {len(LIVE)}개, 출발 칸의 최적 가치 {best[START]:.4f} (가치 반복)")
for r in range(4):
    print("  " + " ".join(CELL.get((r, c), "#") if CELL.get((r, c), "#") in "#GX" else "↑→↓←"[opt[IDS[r, c]]] for c in range(4)))
print(f"상호작용 {STEPS} 걸음, 시드 {SEEDS[0]}~{SEEDS[-1]}, 배운 탐욕 정책의 출발 칸 가치 (정확히 평가)")
scores = {}
for name in ("Q-학습", "SARSA", "Dyna-Q", "액터-크리틱"):
    scores[name] = []
    for seed in SEEDS:
        rng = random.Random(seed)
        table = actor_critic(rng) if name == "액터-크리틱" else value_based(name, rng)
        pi = [row.index(max(row)) for row in table]
        scores[name].append(solve(lambda V, s: q(V, s, pi[s]))[START])
    m, sd, half = summary(scores[name])
    print(f"{name:7s}" + " ".join(f"{x:+.2f}" for x in scores[name]) + f"  평균 {m:.4f} ± {half:.4f} (표준편차 {sd:.4f})")
print("같은 시드끼리 뺀 차이: 액터-크리틱 − 상대")
apart = {}
for name in ("Q-학습", "SARSA", "Dyna-Q"):
    m, _, half = summary([a - b for a, b in zip(scores["액터-크리틱"], scores[name])])
    apart[name] = abs(m) > half
    print(f"  {name:7s}{m:+.4f} ± {half:.4f}  {'0 을 포함하지 않음' if apart[name] else '0 을 포함: 판단 보류'}")
df = len(SEEDS) - 1                         # T_95 를 t 분포의 밀도를 적분해 검산
dens = math.gamma((df + 1) / 2) / math.gamma(df / 2) / math.sqrt(df * math.pi)
area = 0.5 + sum(dens * (1 + ((i + 0.5) * T_95 / 1000) ** 2 / df) ** (-(df + 1) / 2) * T_95 / 1000 for i in range(1000))
assert abs(area - 0.975) < 1e-4
assert abs(solve(lambda V, s: q(V, s, opt[s]))[START] - best[START]) < 1e-5
assert all(max(xs) <= best[START] + 1e-5 for xs in scores.values()) and apart["Dyna-Q"]
print("PASS 네 알고리즘을 같은 걸음 수로 비교했고, 어느 정책도 정확한 최적 가치를 넘지 않는다")
