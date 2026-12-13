def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


control = {'load': (True, 'memory'), 'add': (True, 'alu'), 'branch': (False, None)}
check(control['load'], (True, 'memory'))
check(control['branch'][0], False)
