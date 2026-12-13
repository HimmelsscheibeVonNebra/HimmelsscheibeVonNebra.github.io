def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from itertools import product
check(all(2 * ((x & y) | (c & (x ^ y))) + (x ^ y ^ c) == x + y + c for x, y, c in product(range(2), repeat=3)), True)
