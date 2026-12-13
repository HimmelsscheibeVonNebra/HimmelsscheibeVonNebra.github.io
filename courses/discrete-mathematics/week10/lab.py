def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


check(all(n * n % 2 == n % 2 for n in range(-20, 21)), True)
check(2 ** 2 % 4 == 0 and 2 % 4 != 0, True)
