from collections import Counter
original = [2, 1, 1]
for result in ([], [1, 2, 2], [1, 1, 2]):
    ordered = all(a <= b for a, b in zip(result, result[1:]))
    print(result, "순서", ordered, "원소 보존", Counter(original) == Counter(result))
