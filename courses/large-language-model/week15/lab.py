# 15주차 · 평가의 숫자 다루기: 신뢰구간, 짝지은 비교, 보정 오차, 판정자의 위치 편향, 오염
# 채점 결과는 모두 모의 자료다. 실제 모형이나 판정자를 부르지 않는다.
import math
import random

SEED, Z = 7, 1.96
CORRECT, ITEMS = 18, 20                      # 시험 문제 20개 가운데 18개 정답
BOTH, ONLY_A, ONLY_B, NONE = 150, 18, 6, 26   # 같은 200문제에서 두 모형의 채점표
ANSWERS, OVER = 2000, 2.0                    # 자신감이 로짓에서 OVER 배 부풀려진 모의 응답
PAIRS, WIN_A, BIAS = 4000, 0.6, 0.3          # A 가 정말 나은 비율, 내용과 상관없이 앞의 답을 고를 확률
rng = random.Random(SEED)


def wald(k, n):
    p = k / n
    half = Z * math.sqrt(p * (1 - p) / n)
    return p - half, p + half


def wilson(k, n):                            # |k/n − p| = Z·√(p(1 − p)/n) 의 두 근
    p, c = k / n, Z * Z / n
    half = Z * math.sqrt(p * (1 - p) / n + c / (4 * n))
    return (p + c / 2 - half) / (1 + c), (p + c / 2 + half) / (1 + c)


def coverage(interval, n, p):                # 구간이 참값 p 를 담을 확률: 모든 k 를 더한 정확한 값
    return sum(math.comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1)
               if interval(k, n)[0] <= p <= interval(k, n)[1])


print(f"[1] {ITEMS}문제 중 {CORRECT}개 정답의 95% 구간")
for name, f in (("단순", wald), ("윌슨", wilson)):
    lo, hi = f(CORRECT, ITEMS)
    print(f"  {name} [{lo:.3f}, {hi:.3f}]  참값이 0.9 일 때 실제로 담을 확률 {coverage(f, ITEMS, 0.9):.3f}")
for edge in wilson(CORRECT, ITEMS):
    assert abs((CORRECT / ITEMS - edge)**2 - Z * Z * edge * (1 - edge) / ITEMS) < 1e-12

n = BOTH + ONLY_A + ONLY_B + NONE
pa, pb, m = (BOTH + ONLY_A) / n, (BOTH + ONLY_B) / n, ONLY_A + ONLY_B
z_free = (pa - pb) / math.sqrt((pa * (1 - pa) + pb * (1 - pb)) / n)
z_pair = (pa - pb) / (math.sqrt(m - (ONLY_A - ONLY_B)**2 / n) / n)
exact = min(1.0, 2 * sum(math.comb(m, k) for k in range(min(ONLY_A, ONLY_B) + 1)) / 2**m)
flips = [2 * rng.getrandbits(m).bit_count() - m for _ in range(4000)]      # 엇갈린 문제의 승자를 동전으로 정한다
shuffled = sum(abs(d) >= abs(ONLY_A - ONLY_B) for d in flips) / len(flips)
print(f"[2] A {pa:.3f}, B {pb:.3f}: 따로 본 z={z_free:.2f}, 짝지은 z={z_pair:.2f}, 정확 p={exact:.4f}, 뒤집기 모의 p={shuffled:.4f}")
assert abs(shuffled - exact) < 4 * math.sqrt(exact * (1 - exact) / len(flips)) + 1e-12


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def ece(pairs, bins=10):                     # Σ (칸의 비율)·|칸의 정답률 − 칸의 평균 자신감|
    cells = [[0, 0.0] for _ in range(bins)]
    for conf, ok in pairs:
        cell = cells[min(bins - 1, int(conf * bins))]
        cell[0], cell[1] = cell[0] + 1, cell[1] + ok - conf
    return sum(abs(gap) for _, gap in cells) / len(pairs)


truth = [rng.uniform(0, 3) for _ in range(ANSWERS)]                       # 정답일 확률의 로짓
data = [(OVER * z, rng.random() < sigmoid(z)) for z in truth]             # 모형이 말하는 로짓, 정답 여부
half = ANSWERS // 2                          # 앞의 절반으로 온도를 맞추고 뒤의 절반으로 잰다
nll = {t: -sum(math.log(sigmoid(z / t if ok else -z / t)) for z, ok in data[:half]) / half
       for t in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)}
best = min(nll, key=nll.get)
before, after = (ece([(sigmoid(z / t), ok) for z, ok in data[half:]]) for t in (1.0, best))
print(f"[3] 정답률 {sum(ok for _, ok in data[half:]) / half:.3f}, 평균 자신감 {sum(sigmoid(z) for z, _ in data[half:]) / half:.3f}, "
      f"ECE {before:.3f} → 온도 {best} 로 나눈 뒤 {after:.3f}")
assert best == OVER and after < before / 2

first = second = agree_a = agree = 0
for _ in range(PAIRS):
    better = rng.random() < WIN_A                                         # 이 문제에서 A 가 정말 나은가
    one, two = rng.random() < BIAS or better, rng.random() >= BIAS and better      # A 를 앞에, 뒤에 놓은 판정
    first, second, agree, agree_a = first + one, second + two, agree + (one == two), agree_a + (one and two)
rates = [first / PAIRS, second / PAIRS, (first + second) / 2 / PAIRS, agree_a / agree]
theory = [BIAS + (1 - BIAS) * WIN_A, (1 - BIAS) * WIN_A, BIAS / 2 + (1 - BIAS) * WIN_A, WIN_A]
print(f"[4] A 의 승률 (참값 {WIN_A})   모의 / 이론")
for name, r, t in zip(("늘 앞에", "늘 뒤에", "두 순서 평균", "두 판정이 같은 것만"), rates, theory):
    print(f"  {name}: {r:.3f} / {t:.3f}")
    assert abs(r - t) < 4 * math.sqrt(t * (1 - t) / (PAIRS * (1 - BIAS)))
print("[5] 오염 비율 c 일 때 보이는 점수 c + (1 − c)·a:  " + "  ".join(f"c={c}: {c + (1 - c) * 0.6:.2f}" for c in (0, 0.1, 0.3)))
print(f"PASS 짝지은 비교 p={exact:.4f}, ECE {before:.3f} → {after:.3f}, 위치 편향은 순서를 바꿔 드러난다")
