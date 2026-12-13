def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from itertools import product
functions = list(product(range(3), repeat=2))
check((len(functions), sum(len(set(f)) == 2 for f in functions), sum(len(set(f)) == 3 for f in functions)), (9, 6, 0))
