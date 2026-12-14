# %% 1단계 · 기저와 귀납 단계
for n in range(8):
    total = sum(range(1, n+1))
    assert total + n + 1 == (n+1)*(n+2)//2
    print(n, total)

# %% 2단계 · 정렬 접두부 추적
from collections import Counter
data = [3, 1, 2, 1]
original = data.copy()
for end in range(1, len(data)):
    value = data[end]
    i = end
    while i and data[i-1] > value:
        data[i] = data[i-1]
        i -= 1
    data[i] = value
    prefix = data[:end+1]
    assert prefix == sorted(prefix)
    assert Counter(prefix) == Counter(original[:end+1])
    print(end, prefix)

# %% 3단계 · 종료 조건이 틀린 구현
for values in ([3, 2, 1], [2, 1, 3]):
    partial = sorted(values[:-1]) + values[-1:]
    print(values, "접두부", partial[:-1], "전체 성공", partial == sorted(values))
