from collections import Counter
a, b = [1, 2, 2, 4], [2, 2, 3]
print("집합 교집합:", set(a) & set(b))
print("멀티셋 교집합:", Counter(a) & Counter(b))
