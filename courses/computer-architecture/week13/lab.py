def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from collections import deque
def hits(blocks, sets, ways):
    ways_by_set = [deque(maxlen=ways) for _ in range(sets)]
    total = 0
    for block in blocks:
        entries = ways_by_set[block % sets]
        if block in entries:
            total += 1
            entries.remove(block)
        entries.append(block)
    return total
check(hits([0, 2, 0, 2], 2, 1), 0)
check(hits([0, 2, 0, 2], 1, 2), 2)
