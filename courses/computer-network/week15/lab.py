def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def rate(window, rtt, capacity, flows): return min(window / rtt, capacity / flows)
check(rate(10000, .1, 120000, 1), 100000)
check(rate(10000, .1, 120000, 2), 60000)
