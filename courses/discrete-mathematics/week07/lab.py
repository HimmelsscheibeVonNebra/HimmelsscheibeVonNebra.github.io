# 7주차 종합 실습 · 반복을 합으로, 배율, 상한 상수와 시작점
from math import log2

SIZES = (4, 8, 16, 32)                     # 1단계: 중첩 반복의 크기
DOUBLING = (8, 64, 1024)                   # 2단계: 두 배로 늘려 볼 크기
A, B, UPPER = 2, 9, 3                      # 3단계: A n² + B n ≤ UPPER n²
SCAN = 200                                 # 유한 검사의 상한


# %% 1단계 · 중첩 반복을 합으로 바꾸기
def inner(i):                              # i 번째 바깥 반복에서 안쪽 반복이 도는 횟수
    return sum(1 for j in range(i))


def closed(n):
    return n * (n - 1) // 2


print("[1단계] n=4 의 안쪽 반복:", " + ".join(str(inner(i)) for i in range(4)), "=", sum(map(inner, range(4))))
for n in SIZES:
    count = sum(inner(i) for i in range(n))
    assert count == closed(n)
    print(n, count, round(count / n**2, 3))
running = 0
for n in range(1, SCAN + 1):               # 한 줄씩 더해 가며 공식과 상·하한을 확인한다
    running += inner(n - 1)
    assert running == closed(n)
    assert n < 2 or n * n <= 4 * running <= 2 * n * n
print(f"  2≤n≤{SCAN} 에서 n²/4 ≤ n(n-1)/2 ≤ n²/2")

# %% 2단계 · n을 두 배로 늘리기
print("[2단계] 두 배로 늘린 배율")
for n in DOUBLING:
    ratio = (2 * n * log2(2 * n)) / (n * log2(n))
    assert abs(ratio - (2 + 2 / log2(n))) < 1e-9
    print(n, "n log n 배율", round(ratio, 3), "n² 배율", (2 * n)**2 // n**2)
i, ops, steps = 1, 0, []
while i < 100:                             # i 를 두 배씩 키우며 i 번 일한다
    steps.append(i)
    ops += i
    i *= 2
print("  두 배씩 커지는 작업(n=100):", " + ".join(map(str, steps)), "=", ops)
assert ops == 2 * steps[-1] - 1


# %% 3단계 · 증명의 시작점 찾기
def cost(n):
    return A * n * n + B * n


print(f"[3단계] {A}n²+{B}n ≤ {UPPER}n² 인가")
for n in (8, 9, 10):
    print(n, cost(n), UPPER * n * n, cost(n) <= UPPER * n * n)
failures = [n for n in range(1, SCAN + 1) if cost(n) > UPPER * n * n]
start = max(failures, default=0) + 1
print(f"  실패하는 n: {len(failures)}개, 마지막 실패 {max(failures, default='없음')} → 시작점 n0 = {start}")
assert start == max(1, -(-B // (UPPER - A)))       # 양변을 n 으로 나누면 B ≤ (UPPER-A)n
assert all(cost(n) <= (A + B) * n * n for n in range(1, SCAN + 1))
print(f"  상수를 {A + B} 로 키우면 1≤n≤{SCAN} 에서 실패가 없다")

print("거짓 주장 'n log n ≤ c·n 이 되는 상수 c 가 있다'")
for c in (1, 2, 4, 8, 10):
    counter = next(n for n in range(1, 2**c + 2) if n * log2(n) > c * n)
    print(f"  c={c:2d}: 첫 반례 n={counter}")
    assert counter == 2**c + 1
print(f"PASS 합의 공식과 배율을 직접 센 값으로 확인했고, 상한 {UPPER}n² 의 시작점은 {start} 이다")
