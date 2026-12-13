def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def diagnose(log): return next((stage for stage in ('dns', 'tcp', 'http') if log.get(stage) != 'ok'), 'complete')
check(diagnose({'dns': 'ok', 'tcp': 'ok'}), 'http')
check(diagnose({'dns': 'ok'}), 'tcp')
