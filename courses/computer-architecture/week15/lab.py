def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def detected(ready, period): return ((ready + period - 1) // period) * period
check(detected(12, 5), 15)
check(detected(12, 2), 12)
