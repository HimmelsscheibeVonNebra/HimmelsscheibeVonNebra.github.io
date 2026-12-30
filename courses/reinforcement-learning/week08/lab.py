# 8주차 · n-단계 TD 와 TD(λ): 전방 관점과 후방 관점의 일치, n 과 λ 에 따른 오차
import random

N = 5                                # 6주차와 같은 무작위 행보: A..E = 1..5, 0 과 6 은 종료
START, TRUE = (N + 1) // 2, [s / (N + 1) for s in range(N + 1)]
NAMES = "*ABCDEFGHIJKLMNOPQRS"[:N + 1] + "*"
RUNS, EPISODES = 40, 10
ALPHAS = (0.1, 0.2, 0.3, 0.4)
NS, LAMBDAS = (1, 2, 4, 8), (0.0, 0.4, 0.8, 1.0)
CHECK_ALPHA, CHECK_LAMBDA = 0.1, 0.8
SEED = 8


def episode(rng):                    # 상태열 s_0 … s_T 와 마지막 보상
    s, path = START, [START]
    while 0 < s <= N:
        s += 1 if rng.random() < 0.5 else -1
        path.append(s)
    return path, 1.0 if s > N else 0.0


def new_values():
    return [0.0] + [0.5] * N + [0.0]


def rms(v):                          # 발산해도 표가 깨지지 않게 차이를 백만에서 자른다
    return (sum(min(abs(v[s] - TRUE[s]), 1e6) ** 2 for s in range(1, N + 1)) / N) ** 0.5


def n_return(path, last, v, t, n):   # γ = 1: n 걸음 안에 끝나면 이득, 아니면 n 걸음 뒤의 가치
    return last if t + n >= len(path) - 1 else v[path[t + n]]


def lambda_return(path, last, v, t, lam):    # (1−λ)·Σ λ^(n−1)·G(n) + λ^(T−t−1)·G
    left = len(path) - 1 - t
    mix = sum((1 - lam) * lam ** (n - 1) * n_return(path, last, v, t, n) for n in range(1, left))
    return mix + lam ** (left - 1) * last


def n_step(path, last, v, alpha, n):  # 온라인 n-단계 TD: s_t 는 n 걸음 뒤에 갱신된다
    for t in range(len(path) - 1):
        v[path[t]] += alpha * (n_return(path, last, v, t, n) - v[path[t]])


def td_lambda(path, last, v, alpha, lam, offline=False):     # 후방 관점, 누적 흔적
    e, w = [0.0] * (N + 2), v[:] if offline else v           # 오프라인이면 δ 를 처음 값으로만 계산
    for t in range(len(path) - 1):
        s, nxt = path[t], path[t + 1]
        delta = (last if t == len(path) - 2 else 0.0) + w[nxt] - w[s]
        for x in range(1, N + 1):
            e[x] *= lam
        e[s] += 1
        for x in range(1, N + 1):
            v[x] += alpha * delta * e[x]


rng, v0 = random.Random(SEED), [0.0] + [(0.2, 0.7, 0.4, 0.5, 0.9)[k % 5] for k in range(N)] + [0.0]
path, last = episode(rng)
while len(path) < 8:                 # 되돌아가는 걸음이 있는 에피소드를 고른다
    path, last = episode(rng)
print("에피소드:", " ".join(NAMES[s] for s in path), f" 마지막 보상 {last:.0f}")
print("t 상태  1-단계  2-단계  4-단계  λ-이득")
forward = [0.0] * (N + 2)
for t in range(len(path) - 1):
    gl = lambda_return(path, last, v0, t, CHECK_LAMBDA)
    forward[path[t]] += CHECK_ALPHA * (gl - v0[path[t]])
    print(f"{t:<2d} {NAMES[path[t]]}  " + "".join(f"{n_return(path, last, v0, t, n):8.3f}" for n in (1, 2, 4)) + f"{gl:8.3f}")
off, on = v0[:], v0[:]
td_lambda(path, last, off, CHECK_ALPHA, CHECK_LAMBDA, offline=True)
td_lambda(path, last, on, CHECK_ALPHA, CHECK_LAMBDA)
backward = [a - b for a, b in zip(off, v0)]
online = [a - b for a, b in zip(on, v0)]
for name, inc in (("전방(오프라인)", forward), ("후방(오프라인)", backward), ("후방(온라인)  ", online)):
    print(f"{name} 갱신량: " + " ".join(f"{x:+.5f}" for x in inc[1:N + 1]))
gap = max(abs(a - b) for a, b in zip(forward, backward))
gap_on = max(abs(a - b) for a, b in zip(forward, online))
print(f"전방과의 차이: 오프라인 {gap:.1e}, 온라인 {gap_on:.1e}")

data = []
for run in range(RUNS):              # 모든 설정에 같은 에피소드를 준다
    rng = random.Random(SEED * 1000 + run)
    data.append([episode(rng) for _ in range(EPISODES)])


def score(update, alpha, knob):      # 처음 EPISODES 개 에피소드 동안의 평균 오차
    total = 0.0
    for episodes in data:
        v = new_values()
        for path, last in episodes:
            update(path, last, v, alpha, knob)
            total += rms(v)
    return total / RUNS / EPISODES


table = {}
print(f"\n처음 {EPISODES}개 에피소드의 평균 오차 (시드 {RUNS}개)\n설정       " + "".join(f"    α={a:<4}" for a in ALPHAS))
for name, update, knobs in (("n", n_step, NS), ("λ", td_lambda, LAMBDAS)):
    for knob in knobs:
        row = table[name, knob] = [score(update, a, knob) for a in ALPHAS]
        print(f"{name} = {knob:<5}  " + "".join(f"{x:10.4f}" for x in row))

assert gap < 1e-12 and gap_on > 1e-5                         # 오프라인에서만 정확히 같다
assert max(abs(a - b) for a, b in zip(table["n", 1], table["λ", 0.0])) < 1e-12
assert table["n", 4][0] < table["n", 1][0] and table["λ", 0.8][0] < min(table["λ", 0.0][0], table["λ", 1.0][0])
print("PASS 오프라인 갱신에서 전방과 후방이 같고, n = 1 과 λ = 0 은 둘 다 TD(0) 이다")
