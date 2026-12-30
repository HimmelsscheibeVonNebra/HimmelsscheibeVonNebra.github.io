# 10주차 · 함수 근사와 치명적 삼요소: 상태 묶음 TD(0) 와 두 상태 발산 예
import random

STATES, GROUP, START, GAMMA = 12, 3, 5, 0.95    # 무작위 행보: 왼쪽 끝 밖 -1, 오른쪽 끝 밖 +1
EPISODES, ALPHA0, SEED = 2500, 0.05, 1
G2, STAY, ALPHA2, UPDATES = 0.95, 0.9, 0.1, 500 # 두 상태: 1 → 2, 2 → 2 (확률 STAY) 또는 종료, 보상 0
D1 = 0.5                                        # 정책 밖 분포: 상태 1 을 갱신하는 비율

def solve(a, b):                                # 가우스 소거법으로 a·x = b
    m, n = [row[:] + [v] for row, v in zip(a, b)], len(b)
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [x - f * y for x, y in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]

N, K = STATES, STATES // GROUP
P = [[0.5 if abs(i - j) == 1 else 0.0 for j in range(N)] for i in range(N)]
R = [-0.5] + [0.0] * (N - 2) + [0.5]            # 한 걸음의 평균 보상
true_v = solve([[(i == j) - GAMMA * P[i][j] for j in range(N)] for i in range(N)], R)
visits = solve([[(i == j) - P[j][i] for j in range(N)] for i in range(N)], [float(i == START) for i in range(N)])
d = [v / sum(visits) for v in visits]           # 정책을 따를 때 각 상태에 있는 비율

best = [sum(d[s] * true_v[s] for s in range(k * GROUP, (k + 1) * GROUP)) /
        sum(d[k * GROUP:(k + 1) * GROUP]) for k in range(K)]                    # 참값에 가장 가까운 가중치
A, b = [[0.0] * K for _ in range(K)], [0.0] * K
for s in range(N):                              # TD 고정점: A·w = b
    A[s // GROUP][s // GROUP] += d[s]
    b[s // GROUP] += d[s] * R[s]
    for s2 in range(N):
        A[s // GROUP][s2 // GROUP] -= d[s] * GAMMA * P[s][s2]
fixed = solve(A, b)

rng, w, tail = random.Random(SEED), [0.0] * K, [0.0] * K
for ep in range(EPISODES):                      # 준기울기 TD(0): 묶음마다 가중치 하나
    s, alpha = START, ALPHA0 / (1 + ep / 200)
    while 0 <= s < N:
        s2 = s + rng.choice((-1, 1))
        r = -1 if s2 < 0 else 1 if s2 >= N else 0
        nxt = w[s2 // GROUP] if 0 <= s2 < N else 0.0
        w[s // GROUP] += alpha * (r + GAMMA * nxt - w[s // GROUP])
        s = s2
    if ep >= EPISODES // 2:
        tail = [t + x / (EPISODES - EPISODES // 2) for t, x in zip(tail, w)]

def rms(weights):                               # d 로 가중한 제곱평균제곱근 오차
    return sum(d[s] * (weights[s // GROUP] - true_v[s]) ** 2 for s in range(N)) ** 0.5

print("참값    :", " ".join(f"{v:+.3f}" for v in true_v))
for name, x in (("최선", best), ("TD 고정점", fixed), ("TD 학습", tail)):
    print(f"{name:7s}: 묶음별 가중치 " + " ".join(f"{v:+.3f}" for v in x) + f"   오차 {rms(x):.4f}")
bound = rms(best) / (1 - GAMMA ** 2) ** 0.5
print(f"TD 고정점의 오차 한계 {bound:.4f}")

def two_state(d1, features, bootstrap=True):    # 기대 갱신을 UPDATES 번. 참값은 모두 0
    (x1, x2), w = features, [1.0] * len(features[0])
    for _ in range(UPDATES):
        v1, v2 = (sum(a * c for a, c in zip(x, w)) for x in (x1, x2))
        e1 = (G2 * v2 if bootstrap else 0.0) - v1                   # 기대 TD 오차. 부트스트랩이 없으면 목표는 참 이득 0
        e2 = (G2 * STAY * v2 if bootstrap else 0.0) - v2
        w = [c + ALPHA2 * (d1 * e1 * a + (1 - d1) * e2 * z) for c, a, z in zip(w, x1, x2)]
    return max(abs(sum(a * c for a, c in zip(x, w))) for x in (x1, x2))

on = (1 - STAY) / (2 - STAY)                    # 정책을 따를 때 상태 1 의 비율
factor = 1 + ALPHA2 * (D1 * (2 * G2 - 1) - 4 * (1 - D1) * (1 - G2 * STAY))
print(f"두 상태 예 (특징 1, 2, 처음 w = 1): {UPDATES}번 갱신한 뒤 가장 큰 가치")
cases = {"세 요소 모두": two_state(D1, ((1,), (2,))), "정책 안 분포": two_state(on, ((1,), (2,))),
         "부트스트랩 없음": two_state(D1, ((1,), (2,)), False), "표 (근사 없음)": two_state(D1, ((1, 0), (0, 1)))}
for name, v in cases.items():
    print(f"  {name}: {v:.3e}")

assert max(abs(x - y) for x, y in zip(tail, fixed)) < 0.03
assert rms(best) <= rms(fixed) + 1e-9 and rms(fixed) <= bound + 1e-9
assert abs(cases["세 요소 모두"] / (2 * factor ** UPDATES) - 1) < 1e-9 and factor > 1
assert all(v < 0.1 for name, v in cases.items() if name != "세 요소 모두")
print(f"PASS 묶음 TD 는 고정점에 가고, 두 상태 예는 갱신마다 {factor:.4f}배로 커진다")
