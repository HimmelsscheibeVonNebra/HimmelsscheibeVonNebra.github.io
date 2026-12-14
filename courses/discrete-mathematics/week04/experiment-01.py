from itertools import permutations
numbers = [p for p in permutations(range(10), 3) if p[0] != 0]
assert len(numbers) == 9 * 9 * 8
print("후보 수:", len(numbers))
