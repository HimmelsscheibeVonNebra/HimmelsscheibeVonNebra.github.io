# %% 1단계 · 양화 순서 비교
domain = [0, 1]
answers = (
    all(any(x == y for y in domain) for x in domain),
    any(all(x == y for x in domain) for y in domain),
)
print("∀x∃y, ∃y∀x:", answers)

# %% 2단계 · 약한 정렬 명세 깨기
from collections import Counter
original = [2, 1, 1]
for result in ([], [1, 2, 2], [1, 1, 2]):
    ordered = all(a <= b for a, b in zip(result, result[1:]))
    print(result, "순서", ordered, "원소 보존", Counter(original) == Counter(result))

# %% 3단계 · 유한 검증 범위 표시
from itertools import product
inputs = [list(xs) for n in range(4) for xs in product(range(2), repeat=n)]
assert len(inputs) == 15
print(len(inputs), "개 입력에서 결과 길이 보존:", all(len(sorted(xs)) == len(xs) for xs in inputs))
