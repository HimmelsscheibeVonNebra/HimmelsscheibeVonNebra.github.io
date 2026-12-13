def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def ack(start, received):
    while start in received:
        start += 1
    return start
check(ack(100, {100, 101, 102, 105}), 103)
check(ack(100, set(range(100, 106))), 106)
