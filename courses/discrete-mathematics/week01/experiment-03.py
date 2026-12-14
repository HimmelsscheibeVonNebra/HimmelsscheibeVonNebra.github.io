from itertools import product
inputs = [list(xs) for n in range(4) for xs in product(range(2), repeat=n)]
assert len(inputs) == 15
print(len(inputs), "개 입력에서 결과 길이 보존:", all(len(sorted(xs)) == len(xs) for xs in inputs))
