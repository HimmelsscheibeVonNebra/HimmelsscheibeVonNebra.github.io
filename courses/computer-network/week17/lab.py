def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def get_status(current, supplied): return 304 if current == supplied else 200
check(get_status('"v2"', '"v2"'), 304)
check(get_status('"v2"', '"v1"'), 200)
check(get_status('"v2"', None), 200)
