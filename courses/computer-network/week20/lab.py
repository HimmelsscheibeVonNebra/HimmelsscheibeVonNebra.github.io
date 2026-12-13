def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def completed(delays, timeout, budget):
    for delay in delays:
        if delay <= min(timeout, budget):
            return True
        budget -= min(timeout, budget)
    return False
check(completed([90, 20], 50, 60), False)
check(completed([90, 20], 50, 80), True)
