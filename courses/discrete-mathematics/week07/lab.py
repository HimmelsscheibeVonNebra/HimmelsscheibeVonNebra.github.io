# %% 1단계 · 중첩 반복을 합으로 바꾸기
for n in (4, 8, 16, 32):
    count = sum(1 for i in range(n) for j in range(i))
    assert count == n * (n-1) // 2
    print(n, count, round(count / n**2, 3))

# %% 2단계 · n을 두 배로 늘리기
from math import log2
for n in (8, 64, 1024):
    print(n, "n log n 배율", round(2 * log2(2*n) / log2(n), 3), "n² 배율", 4)

# %% 3단계 · 증명의 시작점 찾기
def cost(n):
    return 2*n*n + 9*n

for n in (8, 9, 10):
    print(n, cost(n), 3*n*n, cost(n) <= 3*n*n)
