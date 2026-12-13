def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from math import isclose
check(isclose(1 / ((1 - .8) + .8 / 4), 2.5), True)
check(isclose(1 / (1 - .8), 5), True)
