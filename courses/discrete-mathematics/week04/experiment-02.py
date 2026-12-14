from itertools import combinations, permutations
people = "ABCDE"
print("역할 있음:", len(list(permutations(people, 2))))
print("역할 없음:", len(list(combinations(people, 2))))
