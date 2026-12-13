def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


check(sum(n % 2 == 0 or n % 3 == 0 for n in range(1, 13)), 8)
