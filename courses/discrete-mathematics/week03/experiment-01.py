universe = set(range(9))
classes = [{x for x in universe if x % 3 == r} for r in range(3)]
assert set.union(*classes) == universe
assert sum(map(len, classes)) == len(universe)
print(classes)
