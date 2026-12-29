# 14주차 · 깊은 신경망 학습: 초기화, 옵티마이저, 드롭아웃, 합성곱을 작은 수치 실험으로 본다
import math
import random

rng = random.Random(0)

# 1) 초기화: ReLU 층 8개(폭 40)를 지날 때 신호 크기(활성값 제곱의 평균)가 어떻게 변하는가
WIDTH, LAYERS = 40, 8
print("초기화 분산       1층 뒤      4층 뒤      8층 뒤")
last = {}
for name, var in (("0.01", 0.01), ("1/n", 1 / WIDTH), ("2/n (He)", 2 / WIDTH)):
    a = [rng.gauss(0, 1) for _ in range(WIDTH)]
    sizes = []
    for _ in range(LAYERS):
        a = [max(0.0, sum(rng.gauss(0, math.sqrt(var)) * v for v in a)) for _ in range(WIDTH)]
        sizes.append(sum(v * v for v in a) / WIDTH)
    last[name] = sizes[-1]
    print(f"{name:<10} {sizes[0]:11.4f} {sizes[3]:11.6f} {sizes[7]:11.8f}")


# 2) 옵티마이저: 길쭉한 그릇 f(x,y) = (x² + 100y²)/2 에서 (10, 1) 부터 100걸음
def grad(p):
    return [p[0], 100 * p[1]]


def run(method, eta, steps=100):
    p, v, m, s, first = [10.0, 1.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], None
    for t in range(1, steps + 1):
        g = grad(p)
        if method == "경사하강":                          # θ ← θ − η·g
            step = [eta * gi for gi in g]
        elif method == "모멘텀":                          # v ← 0.9·v + g,  θ ← θ − η·v
            v = [0.9 * vi + gi for vi, gi in zip(v, g)]
            step = [eta * vi for vi in v]
        else:                                             # Adam: 1차·2차 모멘트의 편향 보정 뒤 θ ← θ − η·m̂/(√ŝ + ε)
            m = [0.9 * mi + 0.1 * gi for mi, gi in zip(m, g)]
            s = [0.999 * si + 0.001 * gi * gi for si, gi in zip(s, g)]
            step = [eta * (mi / (1 - 0.9 ** t)) / (math.sqrt(si / (1 - 0.999 ** t)) + 1e-8) for mi, si in zip(m, s)]
        first = first or step
        p = [pi - di for pi, di in zip(p, step)]
    return (p[0] ** 2 + 100 * p[1] ** 2) / 2, first


print("옵티마이저   학습률   100걸음 뒤 f      첫 걸음 (Δx, Δy)")
result = {}
for method, eta in (("경사하강", 0.018), ("모멘텀", 0.03), ("Adam", 0.5), ("경사하강", 0.021)):
    f_end, first = run(method, eta)
    result[(method, eta)] = (f_end, first)
    print(f"{method:<8} {eta:6.3f} {f_end:14.6g}      ({first[0]:.3f}, {first[1]:.3f})")

# 3) 드롭아웃(역 드롭아웃): 확률 p 로 남기고 1/p 를 곱하면 기댓값이 그대로다
KEEP, a, trials = 0.8, [1.0, 2.0, 3.0, 4.0], 5000
mean = [0.0] * 4
for _ in range(trials):
    dropped = [v / KEEP if rng.random() < KEEP else 0.0 for v in a]
    mean = [m + d / trials for m, d in zip(mean, dropped)]
print(f"드롭아웃 한 번의 예: {dropped},  {trials}번 평균: " + ", ".join(f"{m:.2f}" for m in mean))

# 4) 합성곱: 5×5 그림에 3×3 필터를 한 칸씩 옮기면 출력은 (5 − 3)/1 + 1 = 3 칸
IMAGE = [[0, 0, 1, 1, 1]] * 5        # 왼쪽은 어둡고 오른쪽은 밝은 그림
KERNEL = [[-1, 0, 1]] * 3            # 세로 경계를 찾는 필터
out = [[sum(IMAGE[i + u][j + v] * KERNEL[u][v] for u in range(3) for v in range(3)) for j in range(3)] for i in range(3)]
print("합성곱 출력:", out, " 가중치 수: 합성곱 3×3+1 =", 3 * 3 + 1, ", 완전 연결 25×9+9 =", 25 * 9 + 9)

gd, mom, adam, gd_big = (result[k] for k in (("경사하강", 0.018), ("모멘텀", 0.03), ("Adam", 0.5), ("경사하강", 0.021)))
assert last["0.01"] < 1e-5 < last["1/n"] < last["2/n (He)"] and 0.2 < last["2/n (He)"] < 5
assert mom[0] < gd[0] and gd_big[0] > 100                 # 학습률 0.021 > 2/100 이면 y 방향이 발산한다
assert all(abs(d - 0.5) < 1e-6 for d in adam[1])          # Adam 의 첫 걸음은 기울기 크기와 무관하게 η
assert all(abs(m - v) < 0.1 for m, v in zip(mean, a)) and out == [[3, 3, 0]] * 3
print(f"PASS He 초기화가 신호를 유지({last['2/n (He)']:.2f}), 모멘텀 f={mom[0]:.2g} < 경사하강 f={gd[0]:.2g}, 합성곱 출력 3×3")
