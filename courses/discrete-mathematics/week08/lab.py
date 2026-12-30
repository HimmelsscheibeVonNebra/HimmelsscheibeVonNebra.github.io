# 8주차 종합 실습 · 재귀 트리의 레벨 합, 갈래 수 비교, 이진 탐색의 최악 비교
N = 8                                      # 1단계: 2의 거듭제곱
SIZES = (4, 8, 16)                         # 2단계
BASE = 1                                   # 크기 1인 문제의 비용
BIG = 1024                                 # 2단계: 갈래 수를 비교할 크기
COUNTS = (0, 1, 7, 8, 15, 16)              # 3단계: 후보 수


# %% 1단계 · 재귀 트리 레벨
def level_table(n, branches):              # (문제 수, 문제 크기, 레벨 비용)
    depth = n.bit_length() - 1
    return [(branches**i, n // 2**i, branches**i * (n // 2**i)) for i in range(depth)]


def cost(n, branches, linear):             # 점화식을 정의 그대로 계산한다
    if n == 1:
        return BASE
    return branches * cost(n // 2, branches, linear) + (n if linear else 1)


levels = level_table(N, 2)
print(f"[1단계] T(n) = 2T(n/2) + n, n = {N}")
total = 0
for i, (count, size, work) in enumerate(levels):
    total += work
    print(f"  깊이 {i}: 문제 {count}개 × 크기 {size} = {work}, 누적 {total}")
leaves = 2**len(levels)
print(f"  깊이 {len(levels)}: 잎 {leaves}개 × 비용 {BASE} = {leaves * BASE}, 누적 {total + leaves * BASE}")
print("문제 수, 문제 크기, 레벨 비용:", levels)
print("잎 포함", total + leaves * BASE)
for k in range(11):                        # 재귀, 레벨 합, 닫힌 식을 비교한다
    n = 2**k
    by_levels = sum(row[2] for row in level_table(n, 2)) + n * BASE
    assert cost(n, 2, True) == by_levels == n * k + n * BASE

# %% 2단계 · 세 점화식 비교
print("[2단계] n, 2T(n/2)+n, 2T(n/2)+1, T(n/2)+n")
for n in SIZES:
    print(n, cost(n, 2, True), cost(n, 2, False), cost(n, 1, True))
print(f"  갈래 수만 바꾼 bT(n/2)+n, n={BIG}")
for branches in (2, 3, 4):
    rows = level_table(BIG, branches)
    value = cost(BIG, branches, True)
    print(f"  b={branches}: 첫 레벨 {rows[0][2]}, 마지막 내부 레벨 {rows[-1][2]}, 전체 {value}")
    assert value == sum(row[2] for row in rows) + branches**len(rows) * BASE
print("거짓 주장 'T(n) = 2T(n/2)+n 은 c·n 이하다'")
for c in (2, 4, 8):
    n = 1
    while cost(n, 2, True) <= c * n:
        n *= 2
    print(f"  c={c}: 첫 반례 n={n}, T(n)={cost(n, 2, True)}, c·n={c * n}")


# %% 3단계 · 이진 탐색 경계
def comparisons(n):
    return 0 if n == 0 else 1 + comparisons(n // 2)


def search_steps(n, target):               # 0~n-1 에서 실제로 찾으며 가운데를 본 횟수를 센다
    low, high, steps = 0, n, 0
    while low < high:
        middle, steps = (low + high) // 2, steps + 1
        if target == middle:
            break
        low, high = (middle + 1, high) if target > middle else (low, middle)
    return steps


print("[3단계] 후보 수, 최악 비교")
for n in COUNTS:
    assert comparisons(n) == n.bit_length()
    print(n, comparisons(n))
half = [t / 2 for t in range(-1, 80)]      # 있는 값(정수)과 없는 값(사이)을 모두 찾는다
for n in range(40):
    assert comparisons(n) == max(search_steps(n, t) for t in half if t < n)
broken = [n for n in range(1, 40) if comparisons(n) != (n - 1).bit_length()]
print(f"거짓 주장 '최악 비교는 log2(n) 을 올림한 값': 1~39 의 반례 {broken}")
print(f"PASS 레벨 합과 재귀가 같고 T({N}) = {cost(N, 2, True)}, 이진 탐색의 최악 비교는 실제 탐색과 같다")
