# 4주차 · 동적 계획법: 4×4 격자에서 정책 반복과 가치 반복
GAMMA, SLIP = 0.9, 0.2                   # SLIP 의 절반씩 옆으로 미끄러진다
SIZE, GOAL, MUD = 4, 15, {5, 6, 9}       # 칸 번호 0..15 (왼쪽 위 → 오른쪽 아래)
STEP_R, MUD_R = -1, -5                   # 보통 칸에 들어갈 때, 진흙 칸에 들어갈 때의 보상
MOVES, ARROW = [(-1, 0), (0, 1), (1, 0), (0, -1)], "↑→↓←"
STATES = [s for s in range(SIZE * SIZE) if s != GOAL]

def move(s, a):                          # 벽에 부딪히면 제자리
    r, c = s // SIZE + MOVES[a][0], s % SIZE + MOVES[a][1]
    return r * SIZE + c if 0 <= r < SIZE and 0 <= c < SIZE else s

def outcomes(s, a):                      # [(확률, 다음 상태, 보상)]
    out = []
    for p, b in ((1 - SLIP, a), (SLIP / 2, (a + 1) % 4), (SLIP / 2, (a + 3) % 4)):
        t = move(s, b)
        out.append((p, t, MUD_R if t in MUD else STEP_R))
    return out

MODEL = {(s, a): outcomes(s, a) for s in STATES for a in range(4)}

def q(v, s, a):
    return sum(p * (r + GAMMA * v[t]) for p, t, r in MODEL[s, a])

def evaluate(pi):                        # 정책 평가: (I − γP)V = r 를 부분 피벗 가우스 소거로 푼다
    m = []
    for s in STATES:
        row = [float(s == t) for t in STATES] + [0.0]
        for p, t, r in MODEL[s, pi[s]]:
            row[-1] += p * r
            if t != GOAL:
                row[t] -= GAMMA * p      # GOAL 이 마지막 번호라 상태 번호가 곧 열 번호다
        m.append(row)
    k = len(m)
    for c in range(k):
        j = max(range(c, k), key=lambda i: abs(m[i][c]))
        m[c], m[j] = m[j], m[c]
        for i in range(c + 1, k):
            f = m[i][c] / m[c][c]
            if f:
                m[i] = [x - f * y for x, y in zip(m[i], m[c])]
    v = [0.0] * (k + 1)                  # 종료 상태의 가치는 0
    for i in reversed(range(k)):
        v[i] = (m[i][-1] - sum(m[i][j] * v[j] for j in range(i + 1, k))) / m[i][i]
    return v

def greedy(v, old=None):                 # 지금 행동과 (거의) 같으면 바꾸지 않는다
    pi = {}
    for s in STATES:
        qs = [q(v, s, a) for a in range(4)]
        keep = old is not None and qs[old[s]] > max(qs) - 1e-9
        pi[s] = old[s] if keep else qs.index(max(qs))
    return pi

def picture(pi):
    cells = ["◎" if s == GOAL else ARROW[pi[s]] for s in range(SIZE * SIZE)]
    return "  ".join("".join(cells[i:i + SIZE]) for i in range(0, SIZE * SIZE, SIZE))

print("정책 반복 (모두 ↑ 에서 시작)        V(0)     바뀐 칸")
pi, prev, rounds = {s: 0 for s in STATES}, None, 0
while True:
    v = evaluate(pi)
    assert prev is None or all(a >= b - 1e-9 for a, b in zip(v, prev))   # 정책 개선 정리
    new = greedy(v, pi)
    changed = sum(new[s] != pi[s] for s in STATES)
    print(f"  {rounds}회  {picture(pi)}  {v[0]:8.4f}  {changed:4d}")
    if changed == 0:
        break
    pi, prev, rounds = new, v, rounds + 1
star = v

print("가치 반복 (V = 0 에서 시작)   오차 최댓값    γ^k 상한   탐욕 정책이 최적인가")
u, k, first = [0.0] * 16, 0, None
gap0 = gap = max(abs(x) for x in star)
while gap > 1e-8:
    same = all(q(star, s, a) > star[s] - 1e-9 for s, a in greedy(u).items())
    first = k if same and first is None else first
    if k in (0, 1, 2, 3, 5, 10, 20, 40):
        print(f"  {k:3d}회  V(0) = {u[0]:8.4f}   {gap:12.6f} {GAMMA ** k * gap0:11.6f}   {'예' if same else '아니오'}")
    u = [max(q(u, s, a) for a in range(4)) if s != GOAL else 0.0 for s in range(16)]
    k, old = k + 1, gap
    gap = max(abs(x - y) for x, y in zip(u, star))
    assert gap <= GAMMA * old + 1e-12    # 벨만 연산자의 수축
first = k if first is None else first
print("V* (4줄):")
for i in range(0, 16, SIZE):
    print("  " + " ".join(f"{x:8.3f}" for x in star[i:i + SIZE]))
assert max(abs(star[s] - max(q(star, s, a) for a in range(4))) for s in STATES) < 1e-9
print(f"PASS 정책 반복 {rounds}회와 가치 반복 {k}회(오차 1e-8)가 같은 V* 에 도달, 탐욕 정책은 {first}회부터 최적")
