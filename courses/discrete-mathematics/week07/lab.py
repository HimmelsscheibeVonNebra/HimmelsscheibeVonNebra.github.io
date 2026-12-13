def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def total(n): return 0 if n == 0 else total(n - 1) + n
check([total(n) for n in range(12)], [n * (n + 1) // 2 for n in range(12)])
