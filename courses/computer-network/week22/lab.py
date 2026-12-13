def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from statistics import median
values = [12, 16, None, 14]
successful = [value for value in values if value is not None]
check((len(successful), median(successful)), (3, 14))
check(len(successful) / (len(values) + 1), .6)
