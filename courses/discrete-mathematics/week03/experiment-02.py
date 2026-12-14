groups = [{i} for i in range(5)]
for u, v in [(0, 1), (2, 3), (1, 2)]:
    left = next(s for s in groups if u in s)
    right = next(s for s in groups if v in s)
    if left is not right:
        groups.remove(left)
        groups.remove(right)
        groups.append(left | right)
    print((u, v), sorted(map(sorted, groups)))
