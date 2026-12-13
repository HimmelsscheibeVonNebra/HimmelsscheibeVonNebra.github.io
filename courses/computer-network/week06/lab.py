def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


records = [('request', '192.0.2.1', None), ('reply', '192.0.2.1', '02:00:00:00:00:01')]
cache = {ip: mac for kind, ip, mac in records if kind == 'reply'}
check(cache.get('192.0.2.1'), '02:00:00:00:00:01')
check(cache.get('192.0.2.2'), None)
