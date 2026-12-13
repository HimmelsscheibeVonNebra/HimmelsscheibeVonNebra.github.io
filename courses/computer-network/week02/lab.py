def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def frame(payload): return 14 + max(46, 20 + 20 + payload) + 4
check(frame(100), 158)
check(frame(0), 64)
check(frame(10), 68)
