def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def comparisons(n): return 0 if n == 0 else 1 + comparisons(n // 2)
check([comparisons(n) for n in (0, 1, 7, 8, 16)], [0, 1, 3, 4, 5])
