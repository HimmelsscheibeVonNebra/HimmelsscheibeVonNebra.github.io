def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def formulas(domain): return (all(any(x == y for y in domain) for x in domain), any(all(x == y for x in domain) for y in domain))
check(formulas([0, 1]), (True, False))
check(formulas([0]), (True, True))
