def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def outcome(ttl, routers): return ('drop', ttl) if ttl <= routers else ('arrive', ttl - routers)
check([outcome(ttl, 2) for ttl in (1, 2, 3)], [('drop', 1), ('drop', 2), ('arrive', 1)])
