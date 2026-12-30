# 13주차 · 표본을 늘리는 효과: 다수결, 상관된 오류, 불완전한 검증기
# 언어 모형 대신 "정답률이 P 인 모의 응답기"를 쓴다. 실제 모형을 부르지 않는다.
import itertools
import math
import random

P = 0.6                      # 모의 응답기가 한 번에 맞힐 확률
RHO = 0.3                    # 모든 표본이 같은 답을 베낄 확률 (상관된 오류)
P_LOW, WRONG = 0.4, 4        # 답이 여럿인 문제: 정답률과 오답의 종류 수
TPR, FPR = 0.9, 0.2          # 검증기가 정답을 통과시킬 확률, 오답을 통과시킬 확률
NS = (1, 3, 5, 9, 15)
SEED, TRIALS = 13, 3000
rng = random.Random(SEED)


def majority(n, p):          # 독립 표본 n개(홀수)의 과반이 정답일 확률
    return sum(math.comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n // 2 + 1, n + 1))


def plurality(n, p, wrong):  # 최다 득표, 동점이면 그 가운데 하나를 고르게 뽑는다
    def rest(slots, left, top, ties, ways):       # 남은 표를 오답들에 나눠 준다
        if slots == 0:
            return ways / ties if left == 0 else 0.0
        return sum(rest(slots - 1, left - c, top, ties + (c == top), ways * math.comb(left, c))
                   for c in range(min(left, top) + 1))
    q = (1 - p) / wrong
    return sum(math.comb(n, k) * p**k * q**(n - k) * rest(wrong, n - k, k, 1, 1) for k in range(1, n + 1))


def best_of(n, p, tpr, fpr):  # 통과한 답 가운데 하나, 모두 떨어지면 아무거나 하나
    q = p * tpr + (1 - p) * fpr                   # 표본 하나가 통과할 확률
    none = (1 - q)**n
    return (1 - none) * p * tpr / q + none * p * (1 - tpr) / (1 - q)


def simulate(trial):
    return sum(trial() for _ in range(TRIALS)) / TRIALS


def vote_trial(n, rho):
    n = 1 if rng.random() < rho else n            # 한 답을 모두가 베끼면 표본 하나와 같다
    return sum(rng.random() < P for _ in range(n)) > n / 2


def verify_trial(n):
    drawn = [rng.random() < P for _ in range(n)]
    passed = [ok for ok in drawn if rng.random() < (TPR if ok else FPR)]
    return rng.choice(passed or drawn)


def close(sim, exact):       # 표준오차의 4배 안인가
    return abs(sim - exact) <= 4 * math.sqrt(exact * (1 - exact) / TRIALS)


print(f"[1] 표본 수와 정답률 (P={P}, RHO={RHO}, 검증기 {TPR}/{FPR}, 모의실험 {TRIALS}회, 시드 {SEED})")
print("  n | 독립 다수결 이론 모의 | 상관 다수결 이론 모의 | 검증기 이론 모의")
for n in NS:
    exact = (majority(n, P), RHO * P + (1 - RHO) * majority(n, P), best_of(n, P, TPR, FPR))
    sims = (simulate(lambda: vote_trial(n, 0)), simulate(lambda: vote_trial(n, RHO)), simulate(lambda: verify_trial(n)))
    print(f" {n:2d} |      {exact[0]:.4f} {sims[0]:.4f}    |      {exact[1]:.4f} {sims[1]:.4f}    |  {exact[2]:.4f} {sims[2]:.4f}")
    assert all(close(s, e) for s, e in zip(sims, exact))
limit_ind = 1.0 if P > 0.5 else 0.5 if P == 0.5 else 0.0      # 독립 다수결의 극한은 P 가 1/2 의 어느 쪽인지로 갈린다
limit_rho, limit_ver = RHO * P + (1 - RHO) * limit_ind, P * TPR / (P * TPR + (1 - P) * FPR)
print(f"n 을 끝없이 늘린 한계: 독립 {limit_ind}, 상관 {limit_rho:.4f}, 검증기 {limit_ver:.4f}")

print(f"[2] 정답률 {P_LOW} 인 응답기: 오답이 한 가지일 때와 {WRONG}가지로 흩어질 때")
for n in NS[:4]:
    print(f"  n={n:2d}  오답 1가지 {plurality(n, P_LOW, 1):.4f}   오답 {WRONG}가지 {plurality(n, P_LOW, WRONG):.4f}")

print("[3] 단계별 정답률 r, 단계 수 k 일 때 풀이 전체가 맞을 확률 r^k")
print("  r=0.95  " + "  ".join(f"k={k}: {0.95**k:.3f}" for k in (1, 5, 10, 20)))

# 독립 검산: 공식을 쓰지 않고 표본의 모든 조합을 하나씩 더한다
brute = sum(math.prod(P if ok else 1 - P for ok in c) for c in itertools.product((0, 1), repeat=5) if sum(c) > 2)
brute_pl = 0.0
for c in itertools.product(range(WRONG + 1), repeat=5):      # 0 이 정답
    votes = [c.count(a) for a in range(WRONG + 1)]
    if votes[0] == max(votes):
        brute_pl += P_LOW**votes[0] * ((1 - P_LOW) / WRONG)**(5 - votes[0]) / votes.count(votes[0])
print(f"전수 검산 n=5: 다수결 {brute:.6f}, 최다 득표 {brute_pl:.6f}")
assert abs(brute - majority(5, P)) < 1e-12 and abs(brute_pl - plurality(5, P_LOW, WRONG)) < 1e-12
for p in (P, P_LOW):         # P 가 1/2 보다 크면 표본을 늘릴수록 오르고, 작으면 내린다
    assert (majority(15, p) - majority(5, p)) * (p - 0.5) >= 0
print(f"PASS 다수결 {P} → {majority(15, P):.3f} (n=15), 상관이 있으면 한계 {limit_rho:.2f}, 검증기의 한계 {limit_ver:.3f}")
