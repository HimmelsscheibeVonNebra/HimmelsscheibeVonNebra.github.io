# 11주차 · 심층 Q-네트워크: 손으로 짠 신경망, 재생 버퍼, 목표 신경망으로 격자 문제 풀기
import math
import random

GRID = ["...G", ".#.X", "S..."]                 # G 도착 +1, X 함정 -1 (둘 다 종료), # 벽
GAMMA, STEP_R = 0.9, -0.02                      # 그 밖의 한 걸음은 -0.02
HIDDEN, ETA, BATCH, BUFFER = 12, 0.1, 8, 500
STEPS, SYNC, EPS, DOUBLE, SEED = 1500, 50, 0.3, False, 1
ROWS, COLS, H = len(GRID), len(GRID[0]), HIDDEN
CELLS = [(r, c) for r in range(ROWS) for c in range(COLS) if GRID[r][c] in ".S"]
WIDTH = ROWS + COLS + 1                         # 은닉 뉴런 하나의 가중치: 행 원-핫, 열 원-핫, 절편

def move(s, a):                                 # → (보상, 다음 상태, 종료)
    r, c = s[0] + (-1, 0, 1, 0)[a], s[1] + (0, 1, 0, -1)[a]             # 위, 오른쪽, 아래, 왼쪽
    if not (0 <= r < ROWS and 0 <= c < COLS) or GRID[r][c] == "#":
        r, c = s
    return {"G": 1.0, "X": -1.0}.get(GRID[r][c], STEP_R), (r, c), GRID[r][c] in "GX"

ENV = {(s, a): move(s, a) for s in CELLS for a in range(4)}

def forward(p, s):                              # 가중치는 리스트 p 하나에: 은닉층 H·WIDTH 개, 출력층 4·(H + 1) 개
    h = [math.tanh(p[i + s[0]] + p[i + ROWS + s[1]] + p[i + WIDTH - 1]) for i in range(0, H * WIDTH, WIDTH)] + [1.0]
    return h, [sum(x * y for x, y in zip(p[i:i + H + 1], h)) for i in range(H * WIDTH, len(p), H + 1)]

def gradient(p, s, a, y):                       # 손실 (Q(s, a) - y)²/2 의 기울기를 (자리, 값) 으로. 나머지는 0
    h, q = forward(p, s)
    d, out, g = q[a] - y, H * WIDTH + a * (H + 1), []
    for j in range(H):
        dj, i = d * p[out + j] * (1 - h[j] * h[j]), j * WIDTH           # 역전파: tanh' = 1 - h²
        g += [(out + j, d * h[j]), (i + s[0], dj), (i + ROWS + s[1], dj), (i + WIDTH - 1, dj)]
    return g + [(out + H, d)]

def numeric_gap(p, s, a, y):                    # 역전파와 중심 차분의 가장 큰 차이
    g, worst = dict(gradient(p, s, a, y)), 0.0
    for i in range(len(p)):
        lo, hi = ((forward(p[:i] + [p[i] + e] + p[i + 1:], s)[1][a] - y) ** 2 / 2 for e in (-1e-5, 1e-5))
        worst = max(worst, abs((hi - lo) / 2e-5 - g.get(i, 0.0)))
    return worst

def backup(q, chooser, r, s2, end):             # 목표값 y. 보통의 DQN 은 chooser 가 q 자신이다
    return r if end else r + GAMMA * q[s2][chooser.index(max(chooser))]

q_star = {s: [0.0] * 4 for s in CELLS}          # 가치 반복으로 구한 정답
for _ in range(60):
    for s, a in ENV:
        q_star[s][a] = backup(q_star, q_star.get(ENV[s, a][1]), *ENV[s, a])

rng = random.Random(SEED)
p = [rng.uniform(-0.5, 0.5) for _ in range(H * WIDTH + 4 * (H + 1))]
gap = numeric_gap(p, (2, 0), 1, 0.7)
print(f"가중치 {len(p)}개, 역전파와 수치 미분의 가장 큰 차이 {'1e-8 미만' if gap < 1e-8 else format(gap, '.1e')}")
print("걸음 | Q* 와의 차이 평균, 최대 | 최적 행동을 고르는 상태")
memory, s, log = [], (2, 0), []
for t in range(STEPS + 1):
    if t % SYNC == 0:                           # 목표 신경망 교체. 얼려 두므로 모든 상태의 값을 표로 적어 둔다
        frozen = {x: forward(p, x)[1] for x in CELLS}
    if t % 300 == 0:
        now = {x: forward(p, x)[1] for x in CELLS}
        err = [abs(now[x][a] - q_star[x][a]) for x, a in ENV]
        good = sum(q_star[x][now[x].index(max(now[x]))] > max(q_star[x]) - 1e-9 for x in CELLS)
        log.append((sum(err) / len(err), max(err), good))
        print(f"{t:4d} | {log[-1][0]:.3f}, {log[-1][1]:.3f} | {good}/{len(CELLS)}")
    q = forward(p, s)[1]
    a = rng.randrange(4) if rng.random() < EPS else q.index(max(q))
    r, s2, end = ENV[s, a]
    memory = memory[-BUFFER + 1:] + [(s, a, r, s2, end)] if BUFFER > 1 else [(s, a, r, s2, end)]
    s = rng.choice(CELLS) if end else s2        # 끝나면 아무 칸에서나 다시 시작
    for ms, ma, *rest in rng.choices(memory, k=BATCH):
        chooser = forward(p, rest[1])[1] if DOUBLE else frozen.get(rest[1])
        for i, g in gradient(p, ms, ma, backup(frozen, chooser, *rest)):
            p[i] -= ETA * g
v_net, v_true = max(forward(p, (2, 0))[1]), max(q_star[2, 0])
print(f"출발점의 가치: 신경망 {v_net:.3f}, 정답 {v_true:.4f}")

assert gap < 1e-8 and abs(v_true - (GAMMA ** 4 + STEP_R * (1 + GAMMA + GAMMA ** 2 + GAMMA ** 3))) < 1e-12
assert log[-1][0] < 0.05 and log[-1][2] == len(CELLS) and abs(v_net - v_true) < 0.05
print(f"PASS 신경망이 {len(CELLS)}개 상태 모두에서 최적 행동을 고르고 Q* 와의 평균 차이는 {log[-1][0]:.3f}")
