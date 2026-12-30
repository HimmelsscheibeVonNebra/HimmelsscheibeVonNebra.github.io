# 6주차 종합 실습 · 조건부 표본공간, 갱신 횟수의 기댓값, 시뮬레이션 오차
from fractions import Fraction
from itertools import permutations, product
from math import sqrt
from random import Random

GIVEN_FIRST = (1,)                         # 1단계: 조건 '첫 주사위가 이 값 중 하나'
N = 4                                      # 2단계: 순위의 수
SEED, SIM_N, TRIALS = 42, 20, (20, 200, 2000)   # 3단계

# %% 1단계 · 조건부 표본공간
space = list(product(range(1, 7), repeat=2))
given = [pair for pair in space if pair[0] in GIVEN_FIRST]


def chance(total, sample):
    return Fraction(sum(sum(pair) == total for pair in sample), len(sample))


print("[1단계] 두 주사위의 합이 7")
for sample in (space, given):
    print("표본", len(sample), "확률", chance(7, sample))
print("  합 s     P(s)   P(s|조건)  같은가")
broken = []
for s in range(2, 13):
    p, q = chance(s, space), chance(s, given)
    both = Fraction(sum(sum(x) == s and x in given for x in space), len(space))
    assert q == both / Fraction(len(given), len(space))    # 정의 P(A∩B)/P(B) 와 비교
    if p != q:
        broken.append(s)
    print(f"  {s:4d}{str(p):>9s}{str(q):>12s}  {'같다' if p == q else '다르다'}")
print(f"거짓 주장 '조건을 걸어도 합의 확률은 그대로다': 반례 s = {broken}")


# %% 2단계 · 갱신 횟수의 완전 열거
def records(values):                       # 위치마다 지시변수 1 또는 0
    return [int(value == max(values[:i + 1])) for i, value in enumerate(values)]


def harmonic(n):
    return sum(Fraction(1, i) for i in range(1, n + 1))


orders = [records(order) for order in permutations(range(N))]
print(f"[2단계] 순열 {len(orders)}개")
for i in range(N):
    hits = sum(row[i] for row in orders)
    print(f"  {i + 1}번째 항목이 최고인 순열 {hits:3d}개 → 확률 {Fraction(hits, len(orders))}")
    assert Fraction(hits, len(orders)) == Fraction(1, i + 1)
average = Fraction(sum(map(sum, orders)), len(orders))
assert average == harmonic(N)
print("정확한 평균:", average)
variance = Fraction(sum(sum(row)**2 for row in orders), len(orders)) - average**2
print("  정확한 분산:", variance)
assert variance == sum(Fraction(i - 1, i * i) for i in range(1, N + 1))
for n in range(1, 7):                      # 다른 크기에서도 열거와 비교한다
    rows = [sum(records(order)) for order in permutations(range(n))]
    assert Fraction(sum(rows), len(rows)) == harmonic(n)


# %% 3단계 · 시뮬레이션과 오차
def draw(rng, n):                          # 무작위 순열 하나
    return rng.sample(range(n), n)

rng = Random(SEED)
theory = sum(1 / i for i in range(1, SIM_N + 1))
spread = sum(1 / i - 1 / i**2 for i in range(1, SIM_N + 1))
print(f"[3단계] n={SIM_N}, 이론 분산 {spread:.2f}")
for trials in TRIALS:
    total = 0
    for _ in range(trials):
        maximum = -1
        for value in draw(rng, SIM_N):
            if value > maximum:
                total += 1
                maximum = value
    error, typical = abs(round(total / trials, 3) - round(theory, 3)), sqrt(spread / trials)
    print(trials, round(total / trials, 3), "이론", round(theory, 3), f" 오차 {error:.3f}, 표준편차 {typical:.3f}")
    assert error < 5 * typical
print(f"PASS 지시변수의 확률을 더한 값이 완전 열거의 평균 {average} 과 같고, 시뮬레이션도 그 근처에 온다")
