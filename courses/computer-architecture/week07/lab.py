def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def count(states):
    value = 0
    trace = []
    for enable in states:
        value = (value + enable) % 4
        trace.append(value)
    return trace
check(count([1, 1, 0, 1, 1]), [1, 2, 2, 3, 0])
