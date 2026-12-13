def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from itertools import product
check([sum(bool(bits[0] or bits[-1]) for bits in product(range(2), repeat=n)) for n in (3, 4)], [6, 12])
