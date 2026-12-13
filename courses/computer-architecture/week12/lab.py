def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


check(2 + .05 * 40, 4)
check([r * 3 + c for c in range(3) for r in range(2)], [0, 3, 1, 4, 2, 5])
