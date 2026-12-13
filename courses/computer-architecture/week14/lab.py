def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


def translate(address, table):
    page, offset = divmod(address, 256)
    return table[page] * 256 + offset if page in table else None
check(translate(0x123, {1: 5}), 0x523)
check(translate(0x223, {1: 5}), None)
