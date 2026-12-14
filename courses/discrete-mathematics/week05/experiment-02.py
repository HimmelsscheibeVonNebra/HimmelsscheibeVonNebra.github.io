from itertools import product
words = list(product(range(2), repeat=5))
sets = [{w for w in words if w[i]} for i in (0, 2, 4)]
a, b, c = sets
assert len(a | b | c) == 3 * 16 - 3 * 8 + 4
print(len(a | b | c), "개; 여사건", len(set(words) - (a | b | c)))
