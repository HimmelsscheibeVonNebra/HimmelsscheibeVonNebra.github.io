def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


memory = {0: 4, 4: 5}
cache = [None, None]
hits = total = 0
for address in (0, 4, 0):
    block = address // 4
    slot = block % len(cache)
    hits += cache[slot] == block
    cache[slot] = block
    total += memory[address]
check((hits, total), (1, 13))
