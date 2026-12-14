# %% 1단계 · 재귀 트리 레벨
n = 8
depth = n.bit_length() - 1
levels = [(2**i, n // 2**i, n) for i in range(depth)]
print("문제 수, 문제 크기, 레벨 비용:", levels)
print("잎 포함", sum(row[2] for row in levels) + n)

# %% 2단계 · 세 점화식 비교
def cost(n, branches, linear):
    if n == 1:
        return 1
    return branches * cost(n // 2, branches, linear) + (n if linear else 1)

for n in (4, 8, 16):
    print(n, cost(n, 2, True), cost(n, 2, False), cost(n, 1, True))

# %% 3단계 · 이진 탐색 경계
def comparisons(n):
    return 0 if n == 0 else 1 + comparisons(n // 2)

for n in (0, 1, 7, 8, 15, 16):
    assert comparisons(n) == n.bit_length()
    print(n, comparisons(n))
