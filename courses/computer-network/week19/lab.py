def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def events(verified): return ['ClientHello', 'ServerHello'] + (['Finished', 'HTTP request'] if verified else ['certificate error'])
check(events(True)[-1], 'HTTP request')
check(events(False)[-1], 'certificate error')
