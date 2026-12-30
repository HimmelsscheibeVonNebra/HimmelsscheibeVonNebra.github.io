# 15주차 · 오프라인 학습의 과대평가, 행동 복제의 오차 누적, 보상 성형의 불변성 (정확한 값과 비교)
import math
import random

GAMMA, SLIP, FALL = 0.9, 0.1, 0.6    # 지름길은 확률 FALL 로 떨어져 보상 −1 로 끝난다
ENDS, STATES, ACTS = {0: 0.7, 6: 1.0}, range(1, 6), (0, 1, 2)   # 행동 0=왼쪽 1=오른쪽 2=지름길(두 칸 앞)
BEHAVIOR = (0.35, 0.62, 0.03)        # 자료를 모은 정책: 지름길은 거의 쓰지 않았다
SEED, EPISODES, INIT, C = 18, 40, 1.0, 0.3
BONUS = 0.3                          # 칸 4 에 들어갈 때마다 주는 덤
EPS, T = 0.05, 20                    # 행동 복제의 걸음당 실수 확률과 길이
NAMES = "←→↷"

def moves(s, a):                     # (확률, 다음 칸, 보상), 떨어진 곳은 종료 칸 7
    if a == 2:
        n = min(s + 2, 6)
        return [(FALL, 7, -1.0), (1 - FALL, n, ENDS.get(n, 0.0))]
    d = 1 if a else -1
    return [(p, n, ENDS.get(n, 0.0)) for p, n in ((1 - SLIP, s + d), (SLIP, s - d))]
def q(V, s, a, extra=lambda s, n: 0.0):
    return sum(p * (r + extra(s, n) + GAMMA * V[n]) for p, n, r in moves(s, a))
def solve(backup, sweeps=150):
    V = [0.0] * 8
    for _ in range(sweeps):
        V = [backup(V, s) if s in STATES else 0.0 for s in range(8)]
    return V
def greedy(Qf):
    return [max(ACTS, key=lambda a: Qf(s, a)) for s in STATES]
def true_value(pi):                  # 정책을 진짜 환경에서 평가 (원래 보상)
    return sum(solve(lambda V, s: q(V, s, pi[s - 1]))) / 5

rng = random.Random(SEED)
V_star = solve(lambda V, s: max(q(V, s, a) for a in ACTS))
best = greedy(lambda s, a: q(V_star, s, a))
top = sum(V_star) / 5
log = {(s, a): [] for s in STATES for a in ACTS}
for _ in range(EPISODES):            # 고정된 자료: 더 모을 수 없다
    s = rng.choice(STATES)
    while s in STATES:
        a = rng.choices(ACTS, BEHAVIOR)[0]
        ms = moves(s, a)
        _, n, r = rng.choices(ms, [m[0] for m in ms])[0]
        log[s, a].append((r, n))
        s = n
print("자료의 (칸, 행동) 횟수  ← → ↷")
for s in STATES:
    print(f"  칸 {s}: " + " ".join(f"{len(log[s, a]):4d}" for a in ACTS))
Q0 = {k: rng.uniform(0, INIT) for k in log}   # 자료에 없는 쌍에는 이 초깃값이 끝까지 남는다

def offline(allowed, penalty):       # 자료의 평균으로 하는 Q 반복
    Q = dict(Q0)
    for _ in range(150):
        V = [max((Q[s, a] for a in ACTS if allowed(s, a)), default=0) if s in STATES else 0.0 for s in range(8)]
        Q = {k: sum(r + GAMMA * V[n] for r, n in d) / len(d) - penalty / math.sqrt(len(d)) if d else Q0[k]
             for k, d in log.items()}
    pi = greedy(lambda s, a: Q[s, a] if allowed(s, a) else -9e9)
    return pi, sum(Q[s, pi[s - 1]] for s in STATES) / 5, true_value(pi)

print(f"방법              정책     자료로 본 가치  진짜 가치   (최적 {''.join(NAMES[a] for a in best)} {top:.4f})")
res = [offline(lambda s, a: True, 0), offline(lambda s, a: len(log[s, a]) > 0, 0), offline(lambda s, a: len(log[s, a]) > 0, C)]
for name, (pi, guess, real) in zip(("모든 행동의 max  ", "본 행동만        ", "본 행동 + 비관   "), res):
    print(f"{name} {''.join(NAMES[a] for a in pi)}    {guess:+.4f}       {real:+.4f}")

phi = [-0.1 * (6 - s) for s in range(7)] + [-0.6]             # 오른쪽 끝까지의 거리
zeroed = [p if s in STATES else 0.0 for s, p in enumerate(phi)]
SHAPES = [("퍼텐셜, 종료 칸은 0", lambda s, n: GAMMA * zeroed[n] - zeroed[s]),
          ("퍼텐셜, 종료 칸도 거리", lambda s, n: GAMMA * phi[n] - phi[s]),
          (f"칸 4 에 들어가면 +{BONUS}", lambda s, n: BONUS * (n == 4))]
print("보상 성형             정책     진짜 가치")
shaped = []
for name, F in SHAPES:
    W = solve(lambda V, s: max(q(V, s, a, F) for a in ACTS))
    pi = greedy(lambda s, a: q(W, s, a, F))
    shaped.append((pi, true_value(pi)))
    if F is SHAPES[0][1]:            # Q*' = Q* − Φ 를 확인
        assert all(abs(q(W, s, a, F) - q(V_star, s, a) + zeroed[s]) < 1e-6 for s in STATES for a in ACTS)
    print(f"{name:14s}  {''.join(NAMES[a] for a in pi)}    {shaped[-1][1]:.4f}")

on, cost, recover = 1.0, 0.0, 0.0    # 줄타기: 한 번 벗어나면 돌아오지 못한다 / 바로 돌아온다
for t in range(T):
    on *= 1 - EPS
    cost, recover = cost + 1 - on, recover + EPS
closed = T - (1 - EPS) * (1 - (1 - EPS) ** T) / EPS
print(f"행동 복제: 실수 확률 {EPS}, {T} 걸음의 기대 비용  복구 불가 {cost:.4f} / 복구 가능 {recover:.4f} / 상한 εT(T+1)/2 = {EPS * T * (T + 1) / 2:.2f}")
assert abs(cost - closed) < 1e-9 and recover < cost <= EPS * T * (T + 1) / 2
assert res[0][1] > res[0][2] + 0.2 and res[2][2] > res[0][2] and res[2][1] < res[2][2]
assert shaped[0][0] == best and shaped[1][1] < top - 1e-3 and shaped[2][1] < top - 1e-3
print("PASS 자료 밖 행동은 과대평가되고, 종료 칸을 0 으로 둔 퍼텐셜 성형만 최적 정책을 지킨다")
