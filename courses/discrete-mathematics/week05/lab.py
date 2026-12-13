def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from itertools import product
outcomes = list(product(range(1, 7), repeat=2))
check(sum(a + b == 7 for a, b in outcomes), 6)
check(sum(a + b == 7 for a, b in outcomes if a == 1), 1)
