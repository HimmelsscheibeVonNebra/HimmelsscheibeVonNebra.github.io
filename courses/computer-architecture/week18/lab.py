def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


direct = {'register': 13, 'hits': 1}
associative = {'register': 13, 'hits': 2}
check(direct['register'], associative['register'])
check(associative['hits'] - direct['hits'], 1)
