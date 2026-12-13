def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


groups = [{n for n in range(7) if n % 3 == r} for r in range(3)]
check(groups, [{0, 3, 6}, {1, 4}, {2, 5}])
values = [1, 2, 3, 6]
check([(a, b) for a in values for b in values if a < b and b % a == 0 and not any(a < c < b and c % a == 0 and b % c == 0 for c in values)], [(1, 2), (1, 3), (2, 6), (3, 6)])
