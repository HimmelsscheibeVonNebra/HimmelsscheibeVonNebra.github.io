# 6주차 · 시간차 학습 TD(0): 무작위 행보에서 MC 와 비교하고, 배치 학습의 수렴점을 확인한다
import random

N, START = 5, 3                      # 상태 A..E = 1..5, 0 과 6 은 종료. 오른쪽 끝으로 나가면 보상 1
TRUE = [s / 6 for s in range(N + 1)]
RUNS, EPISODES = 60, 100
ALPHAS = {"TD": (0.05, 0.10, 0.15), "MC": (0.01, 0.02, 0.04)}
BATCH = 20                           # 배치 실험의 에피소드 수
SEED = 6


def episode(rng):                    # (상태, 보상, 다음 상태) 의 목록
    s, steps = START, []
    while 0 < s <= N:
        nxt = s + (1 if rng.random() < 0.5 else -1)
        steps.append((s, 1.0 if nxt > N else 0.0, nxt))
        s = nxt
    return steps


def rms(v):
    return (sum((v[s] - TRUE[s]) ** 2 for s in range(1, N + 1)) / N) ** 0.5


def new_values():                    # 종료 상태는 0, 나머지는 0.5 에서 시작
    return [0.0] + [0.5] * N + [0.0]


v = new_values()
print("첫 에피소드의 TD(0) 갱신 (α = 0.1)")
for s, r, nxt in episode(random.Random(SEED)):
    delta = r + v[nxt] - v[s]        # TD 오차 (γ = 1)
    v[s] += 0.1 * delta
    if delta:
        print(f"  {'ABCDE'[s - 1]}: δ = {delta:+.3f} → V = {v[s]:.3f}")

data = []
for run in range(RUNS):              # 모든 방법에 같은 에피소드를 준다
    rng = random.Random(SEED * 1000 + run)
    data.append([episode(rng) for _ in range(EPISODES)])
marks, result = (1, 10, 25, 50, 100), {}
print(f"\n평균 제곱근 오차 (시드 {RUNS}개의 평균)\n방법   α     " + "".join(f"{m:>7d}회" for m in marks))
for method, alphas in ALPHAS.items():
    for alpha in alphas:
        err = [0.0] * (EPISODES + 1)
        for episodes in data:
            v = new_values()
            for k, steps in enumerate(episodes, 1):
                if method == "TD":
                    for s, r, nxt in steps:
                        v[s] += alpha * (r + v[nxt] - v[s])
                else:                # 매 방문 MC. 이득은 마지막 보상과 같다
                    g = steps[-1][1]
                    for s, _, _ in steps:
                        v[s] += alpha * (g - v[s])
                err[k] += rms(v) / RUNS
        result[method, alpha] = err
        print(f" {method}   {alpha:.2f}  " + "".join(f"{err[m]:8.3f}" for m in marks))

# 배치 학습: 같은 자료를 수렴할 때까지 되풀이한다
batch = data[0][:BATCH]
trans = [(s, r, nxt, steps[-1][1]) for steps in batch for s, r, nxt in steps]
visits = [sum(1 for t in trans if t[0] == s) for s in range(N + 1)]
moves = {}
for s, r, nxt, g in trans:           # 같은 전이는 묶어서 센다
    moves[s, r, nxt] = moves.get((s, r, nxt), 0) + 1
td, step = new_values(), 0.5 / max(visits)
for sweep in range(1, 5001):
    inc = [0.0] * (N + 2)
    for (s, r, nxt), c in moves.items():
        inc[s] += step * c * (r + td[nxt] - td[s])
    td = [x + d for x, d in zip(td, inc)]
    if max(map(abs, inc)) < 1e-12:
        break
mc = [0.0] + [sum(t[3] for t in trans if t[0] == s) / visits[s] for s in range(1, N + 1)]
# 확실성 등가 해: 자료의 전이 비율을 참으로 여긴 과정의 정확한 가치. 이웃으로만 움직이는 사슬이라 닫힌 식이 있다
prods = [1.0]                        # prods[k] = (상태 1..k 의 왼쪽 횟수 / 오른쪽 횟수) 의 곱
for s in range(1, N + 1):
    prods.append(prods[-1] * moves[s, 0.0, s - 1] / moves[s, 1.0 if s == N else 0.0, s + 1])
ce = [sum(prods[:s]) / sum(prods) for s in range(N + 1)]


def fit(v):                          # 자료 속 이득에 대한 평균 제곱 오차
    return sum((t[3] - v[t[0]]) ** 2 for t in trans) / len(trans)


print(f"\n배치 학습 (에피소드 {BATCH}개, TD 는 {sweep}번 훑고 멈춤)\n             A      B      C      D      E    참값과의 오차  자료 속 이득과의 오차")
for name, v in (("배치 TD ", td), ("모형의 해", ce), ("배치 MC ", mc)):
    print(f"{name}  " + "  ".join(f"{x:.3f}" for x in v[1:N + 1]) + f"      {rms(v):.4f}          {fit(v):.4f}")

assert max(abs(a - b) for a, b in zip(td, ce)) < 1e-6
assert max(abs(td[s] - mc[s]) for s in range(1, N + 1)) > 0.01 and fit(mc) < fit(td)
assert min(result["TD", a][100] for a in ALPHAS["TD"]) < min(result["MC", a][100] for a in ALPHAS["MC"])
print("PASS TD(0) 의 오차가 더 작고, 배치 TD 는 자료로 만든 모형의 정확한 해로 수렴한다")
