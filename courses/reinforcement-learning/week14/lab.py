# 14주차 · 신뢰 영역과 PPO: 대리 목적함수의 한계, 잘린 목적함수와 KL 추적, 결정적 정책 경사 검산
import math
import random

GAMMA, LAM, SLIP, CLIP = 0.9, 0.9, 0.1, 0.2
P0 = 0.1                             # 두 칸 문제의 현재 정책: 두 칸 모두 확률 P0 로 '오른쪽'
ENDS, STATES = {0: 0.7, 6: 1.0}, range(1, 6)   # 13주차의 복도
SEED, UPDATES, BATCH, EPOCHS, ALPHA, ALPHA_V = 1, 25, 20, 10, 10.0, 0.5

def J2(p):                           # 칸 가: 왼쪽 → 보상 0.3 종료, 오른쪽 → 칸 나 / 칸 나: 왼쪽 → 1, 오른쪽 → 0
    return (1 - p) * 0.3 + p * GAMMA * (1 - p)

def kl(p, q):
    return sum(a * math.log(a / b) for a, b in zip(p, q))

V_b = 1 - P0
V_a = J2(P0)
adv2 = [(0.3 - V_a, GAMMA * V_b - V_a), (1 - V_b, 0 - V_b)]   # 칸마다 (왼쪽, 오른쪽)의 이점
print(f"두 칸 문제: J(현재) = {V_a:.4f}\n  p'     대리 L    실제 J    항등식 J    KL(칸마다)")
rows = []
for p in (0.1, 0.2, 0.3, 0.5, 0.7, 0.9):
    gain = [(1 - p) * l + p * r for l, r in adv2]             # Σ_a π'(a)·A(s, a)
    L = V_a + gain[0] + GAMMA * P0 * gain[1]                  # 방문 무게는 옛 정책의 것
    identity = V_a + gain[0] + GAMMA * p * gain[1]            # 방문 무게를 새 정책의 것으로
    rows.append((L, J2(p)))
    print(f" {p:.1f}   {L:.4f}   {J2(p):.4f}   {identity:.4f}   {kl((1 - P0, P0), (1 - p, p)):.4f}")
    assert abs(identity - J2(p)) < 1e-12

def q(V, s, a):                      # 행동 0=왼쪽 1=오른쪽
    d = 1 if a else -1
    return sum(p * (ENDS.get(n, 0.0) + GAMMA * V[n]) for p, n in ((1 - SLIP, s + d), (SLIP, s - d)))

def solve(backup):                   # 고정점까지 반복, 다섯 칸 평균 가치를 돌려준다
    V = [0.0] * 7
    for _ in range(100):
        V = [backup(V, s) if s in STATES else 0.0 for s in range(7)]
    return sum(V) / 5

def softmax(h):
    e = [math.exp(x - max(h)) for x in h]
    return [x / sum(e) for x in e]

def train(clip, show=False):
    rng, theta, V, worst = random.Random(SEED), [[0.0, 0.0] for _ in range(7)], [0.0] * 7, [0, 0, 0]
    for k in range(1, UPDATES + 1):
        old, data = [softmax(h) for h in theta], []
        for _ in range(BATCH):       # 옛 정책으로 자료를 모으고 GAE 를 계산한다
            s, path = rng.choice(STATES), []
            while s in STATES:
                a = int(rng.random() < old[s][1])
                n = s + (1 if (a == 1) != (rng.random() < SLIP) else -1)
                path.append((s, a, ENDS.get(n, 0.0) + GAMMA * V[n] - V[s]))
                s = n
            acc = 0.0
            for s, a, delta in reversed(path):
                acc = delta + GAMMA * LAM * acc
                data.append((s, a, acc, acc + V[s]))
        for _ in range(EPOCHS):      # 같은 자료로 여러 번 오른다
            now, g = [softmax(h) for h in theta], [[0.0, 0.0] for _ in range(7)]
            for s, a, adv, _ in data:
                ratio = now[s][a] / old[s][a]
                if clip and (ratio > 1 + clip if adv > 0 else ratio < 1 - clip):
                    continue         # min 이 잘린 쪽을 골랐다: 기울기 0
                for b in (0, 1):
                    g[s][b] += ratio * adv * ((b == a) - now[s][b]) / len(data)
            theta = [[x + ALPHA * d for x, d in zip(h, gh)] for h, gh in zip(theta, g)]
        for s, _, _, target in data:
            V[s] += ALPHA_V / BATCH * (target - V[s])
        new = [softmax(h) for h in theta]
        ratios = [new[s][a] / old[s][a] for s, a, _, _ in data]
        sur = sum(min(r * x[2], max(1 - CLIP, min(1 + CLIP, r)) * x[2]) for r, x in zip(ratios, data)) / len(data)
        gain = sur - sum(x[2] for x in data) / len(data)
        d_kl = sum(kl(old[s], new[s]) for s, _, _, _ in data) / len(data)
        out = sum(abs(r - 1) > CLIP for r in ratios) / len(ratios)
        value = solve(lambda U, s: sum(new[s][a] * q(U, s, a) for a in (0, 1)))
        worst = [max(worst[0], d_kl), max(worst[1], max(ratios)), value, new[1:6]]
        if show and k in (1, 2, 3, 5, 10, UPDATES):
            print(f" {k:3d}    {gain:+.4f}      {d_kl:.4f}    {out:4.0%}     {max(ratios):.3f}      {value:.4f}")
    return worst

best = solve(lambda V, s: max(q(V, s, 0), q(V, s, 1)))
print(f"PPO, ε = {CLIP}, 최적 평균 가치 {best:.4f}\n갱신  잘린 목적 증가   평균 KL  범위 밖  최대 비율  정확한 가치")
ppo, raw = train(CLIP, True), train(None)
print(f"가장 큰 평균 KL: 자름 {ppo[0]:.4f}, 안 자름 {raw[0]:.4f} / 가장 큰 비율 {ppo[1]:.3f}, {raw[1]:.3f}")
for name, run in (("자름", ppo), ("안 자름", raw)):
    print(f"  {name}: 마지막 가치 {run[2]:.4f}, π(오른쪽) = " + " ".join(f"{p[1]:.2f}" for p in run[3]))

def J_lq(th):                        # s' = s + a, 보상 −(s² + a²), a = θs, s_0 = 1 의 닫힌 식
    return -(1 + th * th) / (1 - GAMMA * (1 + th) ** 2)

th = -0.4
dq_da = -2 * th + 2 * GAMMA * J_lq(th) * (1 + th)             # s = 1 에서 ∂Q/∂a, a = θs
dpg = dq_da / (1 - GAMMA * (1 + th) ** 2)                     # Σ γ^t s_t²·(∂Q/∂a)
fd = (J_lq(th + 1e-5) - J_lq(th - 1e-5)) / 2e-5
print(f"결정적 정책 경사 {dpg:.6f}, 수치 미분 {fd:.6f}")
assert rows[-1][0] > rows[0][0] and rows[-1][1] < rows[0][1]
assert ppo[0] < 0.1 < raw[0] and ppo[1] > 1 + CLIP and 0 <= best - ppo[2] < 0.02 and abs(dpg - fd) < 1e-6
print(f"PASS 대리 목적은 가까이에서만 맞고, PPO 의 가치 {ppo[2]:.4f} 는 최적 {best:.4f} 에 근접")
