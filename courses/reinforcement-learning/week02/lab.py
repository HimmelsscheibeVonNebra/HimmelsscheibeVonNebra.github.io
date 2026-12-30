# 2주차 · 다중 슬롯머신: 탐욕, ε-탐욕, UCB 의 후회 비교
import math
import random

MEANS = [0.3, 0.5, 0.7]                  # 팔마다 보상 1 이 나올 확률 (에이전트는 모른다)
EPS, C = 0.1, math.sqrt(2)               # ε-탐욕의 ε, UCB 보너스 C·√(ln t / N)
T, RUNS, SEED = 500, 40, 1
SHORT, SHORT_RUNS = 8, 2000              # 정확한 값과 맞춰 볼 짧은 실험
K, BEST = len(MEANS), max(MEANS)

def scores(rule, n, q, t):               # 팔마다 점수. 안 당겨 본 팔이 먼저다
    if 0 in n:
        return [1 if c == 0 else 0 for c in n]
    if rule == "UCB":
        return [q[a] + C * math.sqrt(math.log(t) / n[a]) for a in range(K)]
    return q

def probs(rule, n, q, t):                # 팔을 고를 확률. 동점이면 번호가 작은 팔
    sc = scores(rule, n, q, t)
    top = sc.index(max(sc))
    e = EPS if rule == "ε-탐욕" and 0 not in n else 0
    return [e / K + (1 - e) * (a == top) for a in range(K)]

def run(rule, steps, rng, marks=()):
    n, q, regret, log = [0] * K, [0.0] * K, 0.0, []
    for t in range(1, steps + 1):
        p, u, a = probs(rule, n, q, t), rng.random(), 0
        while a < K - 1 and u >= p[a]:
            u -= p[a]
            a += 1
        r = 1 if rng.random() < MEANS[a] else 0
        n[a] += 1
        q[a] += (r - q[a]) / n[a]        # 점진적 평균
        regret += BEST - MEANS[a]
        if t in marks:
            log.append(regret)
    assert abs(regret - sum((BEST - m) * c for m, c in zip(MEANS, n))) < 1e-6   # 후회 = Σ Δ_a·N_a
    return regret, n, log

def exact(rule, steps):                  # (당긴 횟수, 성공 횟수) 의 확률을 모두 따라가 기대 후회를 구한다
    dist, total = {((0,) * K, (0,) * K): 1.0}, 0.0
    for t in range(1, steps + 1):
        new = {}
        for (n, s), w in dist.items():
            q = [s[a] / n[a] if n[a] else 0.0 for a in range(K)]
            for a, p in enumerate(probs(rule, n, q, t)):
                if p == 0:
                    continue
                total += w * p * (BEST - MEANS[a])
                n2 = n[:a] + (n[a] + 1,) + n[a + 1:]
                for r, pr in ((1, MEANS[a]), (0, 1 - MEANS[a])):
                    key = (n2, s[:a] + (s[a] + r,) + s[a + 1:])
                    new[key] = new.get(key, 0.0) + w * p * pr
        dist = new
    return total

rng = random.Random(SEED)
q = 0.0
for i, r in enumerate([1, 0, 0, 1, 1], 1):
    q += (r - q) / i
    print(f"점진적 평균: {i}번째 보상 {r} → Q = {q:.4f}")
assert abs(q - 3 / 5) < 1e-12

print(f"\n{SHORT}번 당길 때의 기대 후회      정확한 값   모의실험 {SHORT_RUNS}번")
for rule in ("탐욕", "UCB"):
    xs = [run(rule, SHORT, rng)[0] for _ in range(SHORT_RUNS)]
    m = sum(xs) / SHORT_RUNS
    se = (sum((x - m) ** 2 for x in xs) / (SHORT_RUNS - 1) / SHORT_RUNS) ** 0.5
    ex = exact(rule, SHORT)
    print(f"  {rule:<6} {ex:27.4f} {m:12.4f} ± {se:.4f}")
    assert abs(m - ex) < 4 * se

marks = (50, 100, 200, T)
print(f"\n평균 후회 ({RUNS}번 반복)" + "".join(f"  t={m:<4}" for m in marks) + " 팔별 평균 횟수")
final = {}
for rule in ("탐욕", "ε-탐욕", "UCB"):
    rs = [run(rule, T, rng, marks) for _ in range(RUNS)]
    curve = [sum(r[2][i] for r in rs) / RUNS for i in range(len(marks))]
    pulls = [sum(r[1][a] for r in rs) / RUNS for a in range(K)]
    stuck = sum(r[1][MEANS.index(BEST)] < T / 2 for r in rs)
    final[rule] = curve[-1]
    print(f"  {rule:<6}          " + "".join(f"{c:8.2f}" for c in curve) + "  "
          + " ".join(f"{p:6.1f}" for p in pulls) + f"  최선의 팔이 절반 미만: {stuck}번")
assert final["UCB"] < final["탐욕"] and final["ε-탐욕"] < final["탐욕"]
print(f"PASS 후회 = 격차 × 횟수의 합이고, 탐욕의 후회 {final['탐욕']:.1f} 가 가장 크다")
