def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


state = (40, 'user')
saved = state
state = (128, 'kernel')
check(state, (128, 'kernel'))
state = saved
check(state, (40, 'user'))
