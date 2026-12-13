def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def cycles(depth, instructions, stalls): return depth + instructions - 1 + stalls
check(cycles(5, 4, 0), 8)
check(cycles(5, 4, 2), 10)
