def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def cached(now, received, ttl): return received <= now < received + ttl
check([cached(t, 100, 30) for t in (129, 130, 131)], [True, False, False])
