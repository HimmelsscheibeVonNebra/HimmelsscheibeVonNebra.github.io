def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


check((10 / 4, 10 * 2), (2.5, 20))
check(8 * 3, 24)
