# 5주차 · 몬테카를로: 첫 방문·매 방문, 중요도 표집의 분산 (5상태 무작위 행보)
import random

N = 5                                # 상태 A..E = 1..5, 0 과 6 은 종료. 오른쪽 끝으로 나가면 보상 1
START = 3                            # C 에서 출발
B_RIGHT, PI_RIGHT = 0.5, 0.7         # 행동 정책 b 와 목표 정책 π 가 오른쪽을 고를 확률
EPISODES, BATCH, REPEAT = 1000, 50, 300
SEED = 5
rng = random.Random(SEED)


def solve(left, right):              # x(s) = left·x(s−1) + right·x(s+1), x(0)=0, x(6)=1 을 소거법으로 푼다
    c, d = [0.0], [0.0]              # x(s) = c[s]·x(s+1) + d[s]
    for s in range(1, N + 1):
        m = 1 - left * c[-1]
        c.append(right / m)
        d.append(left * d[-1] / m)
    x = [0.0] * (N + 1) + [1.0]
    for s in range(N, 0, -1):
        x[s] = c[s] * x[s + 1] + d[s]
    return x


def episode(p_right, s=START):       # 지나간 상태들과 마지막 상태를 돌려준다
    path = []
    while 0 < s <= N:
        path.append(s)
        s += 1 if rng.random() < p_right else -1
    return path, 1.0 if s > N else 0.0


v_b, v_pi = solve(1 - B_RIGHT, B_RIGHT), solve(1 - PI_RIGHT, PI_RIGHT)
first, every = [[0, 0.0] for _ in range(N + 1)], [[0, 0.0] for _ in range(N + 1)]
for _ in range(EPISODES):            # γ = 1 이고 보상이 끝에만 있어 모든 시점의 이득이 같다
    path, g = episode(B_RIGHT)
    for table, visits in ((first, set(path)), (every, path)):
        for s in visits:
            table[s][0] += 1
            table[s][1] += g
print(f"정책 b 의 가치, 에피소드 {EPISODES}개\n상태  정확값  첫 방문(횟수)   매 방문(횟수)")
for s in range(1, N + 1):
    print(f"  {'ABCDE'[s - 1]}   {v_b[s]:.3f}   {first[s][1] / first[s][0]:.3f} ({first[s][0]:4d})   "
          f"{every[s][1] / every[s][0]:.3f} ({every[s][0]:4d})")

# 중요도 표집: b 로 만든 에피소드로 π 의 가치를 잰다
up, down = PI_RIGHT / B_RIGHT, (1 - PI_RIGHT) / (1 - B_RIGHT)
second = solve((1 - PI_RIGHT) * down, PI_RIGHT * up)[START]   # E[(ρG)²] 도 같은 꼴의 연립방정식
var_exact = second - v_pi[START] ** 2
ordinary, weighted, singles = [], [], []
for _ in range(REPEAT):
    top = bottom = 0.0
    for _ in range(BATCH):
        path, g = episode(B_RIGHT)
        end = N + 1 if g else 0
        ups = (len(path) + end - START) // 2                  # 오른쪽 걸음 수
        rho = up ** ups * down ** (len(path) - ups)
        singles.append(rho * g)
        top, bottom = top + rho * g, bottom + rho
    ordinary.append(top / BATCH)
    weighted.append(top / bottom)


def stats(xs, truth):                # 평균과 평균 제곱 오차
    return sum(xs) / len(xs), sum((x - truth) ** 2 for x in xs) / len(xs)


(o_mean, o_mse), (w_mean, w_mse), (s_mean, s_var) = (stats(x, v_pi[START]) for x in (ordinary, weighted, singles))
print(f"\n목표 정책의 V(C) 정확값 {v_pi[START]:.4f},  b 의 V(C) {v_b[START]:.4f}")
print(f"ρG 하나의 분산: 정확값 {var_exact:.4f}, 표본 {s_var:.4f}")
print(f"에피소드 {BATCH}개 추정을 {REPEAT}번 반복\n  보통 중요도 표집: 평균 {o_mean:.4f}, 평균 제곱 오차 {o_mse:.5f} (이론 {var_exact / BATCH:.5f})")
print(f"  가중 중요도 표집: 평균 {w_mean:.4f}, 평균 제곱 오차 {w_mse:.5f}")

assert all(abs(v_b[s] - s / 6) < 1e-12 for s in range(1, N + 1))
assert all(abs(t[s][1] / t[s][0] - v_b[s]) < 0.08 for t in (first, every) for s in range(1, N + 1))
assert abs(o_mean - v_pi[START]) < 4 * (var_exact / BATCH / REPEAT) ** 0.5     # 표준오차의 4배 이내
assert abs(s_var - var_exact) < 0.15 * var_exact and w_mse < o_mse
print("PASS 표본 이득의 평균이 정확한 가치에 가깝고, 가중 중요도 표집의 오차가 더 작다")
