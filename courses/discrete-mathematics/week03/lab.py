# %% 1단계 · 나머지류 만들기
universe = set(range(9))
classes = [{x for x in universe if x % 3 == r} for r in range(3)]
assert set.union(*classes) == universe
assert sum(map(len, classes)) == len(universe)
print(classes)

# %% 2단계 · 간선과 그룹 합치기
groups = [{i} for i in range(5)]
for u, v in [(0, 1), (2, 3), (1, 2)]:
    left = next(s for s in groups if u in s)
    right = next(s for s in groups if v in s)
    if left is not right:
        groups.remove(left)
        groups.remove(right)
        groups.append(left | right)
    print((u, v), sorted(map(sorted, groups)))

# %% 3단계 · 부분순서와 대칭 비교
items = [1, 2, 3, 6]
edges = [(a,b) for a in items for b in items if a < b and b % a == 0
         and not any(a < middle < b and middle % a == 0 and b % middle == 0 for middle in items)]
assert (1, 6) not in edges
print("하세 간선:", edges)
