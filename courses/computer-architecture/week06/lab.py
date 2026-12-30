# 6주차 · 전가산기 진리표에서 올림 전달 덧셈기, 뺄셈, 게이트 지연까지
from itertools import product

X, Y, WIDTH = 0b1011, 0b0110, 4                      # 자리별로 추적할 덧셈
SUBTRACT = [(5, 3), (3, 5)]                          # 같은 덧셈기로 계산할 뺄셈


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"    검사 통과: {actual!r}")


def full_adder(x, y, c):
    g = x & y                                        # 이 자리에서 올림이 새로 생긴다
    p = x ^ y                                        # 들어온 올림을 넘겨준다
    return p ^ c, g | (p & c)                        # (S, C)


def add(x, y, c0=0, width=WIDTH, trace=False):
    total, c = 0, c0
    for i in range(width):
        a, b = x >> i & 1, y >> i & 1
        s, following = full_adder(a, b, c)
        if trace:
            print(f"     {i}    {a} {b} {c}    {a & b} {a ^ b}    {s}     {following}")
        total, c = total | s << i, following
    return total, c


def ripple_delay(width):                             # 게이트마다 지연 1. (마지막 합, 마지막 올림)의 시각
    pg = 1
    c = s = 0
    for _ in range(width):
        s = max(pg, c) + 1                           # XOR
        c = max(pg, c) + 1 + 1                       # AND 다음 OR
    return s, c


def lookahead_delay_16():                            # 4비트씩 네 묶음, 두 층
    pg = 1
    group_g = pg + 2                                 # 묶음의 생성 G: AND, OR
    group_carry = group_g + 2                        # 묶음 사이의 올림: AND, OR
    inner_carry = group_carry + 2                    # 묶음 안의 올림: AND, OR
    return inner_carry + 1                           # 합의 XOR


print("[1] 전가산기   x y c    S C   2C+S")
for x, y, c in product(range(2), repeat=3):
    s, carry = full_adder(x, y, c)
    print(f"               {x} {y} {c}    {s} {carry}    {2 * carry + s}")
check(all(2 * full_adder(x, y, c)[1] + full_adder(x, y, c)[0] == x + y + c
          for x, y, c in product(range(2), repeat=3)), True)

print(f"[2] {X:0{WIDTH}b} + {Y:0{WIDTH}b}\n    자리  x y c    g p    S  다음 올림")
total, carry = add(X, Y, trace=True)
print(f"    합 {total:0{WIDTH}b}, 올림 {carry} → {X} + {Y} = {(carry << WIDTH) + total}")
check((carry << WIDTH) + total, X + Y)

print("[3] 뺄셈: 둘째 입력을 뒤집고 c0 = 1")
MASK = (1 << WIDTH) - 1
for a, b in SUBTRACT:
    d, carry = add(a, b ^ MASK, 1)
    print(f"    {a} - {b}: {a:0{WIDTH}b} + {b ^ MASK:0{WIDTH}b} + 1 → {d:0{WIDTH}b}, 올림 {carry}")
check(all(add(a, b ^ MASK, 1) == ((a - b) & MASK, int(a >= b)) for a in range(MASK + 1) for b in range(MASK + 1)), True)

print("[4] 폭    마지막 합  마지막 올림 (올림 전달)")
for n in (4, 8, 16, 32):
    s, c = ripple_delay(n)
    print(f"    {n:2d}      {s:3d}       {c:3d}")
    assert (s, c) == (2 * n, 1 + 2 * n)
print(f"    16비트 두 층 올림 예견의 마지막 합: {lookahead_delay_16()}")
assert lookahead_delay_16() == 8
print("PASS 전가산기 8가지 입력, 4비트 덧셈·뺄셈, 게이트 지연")
