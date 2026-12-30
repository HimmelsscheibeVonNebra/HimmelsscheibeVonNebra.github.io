# 5주차 · 시프트 곱셈과 나눗셈을 한 단계씩 추적하고 단정밀도 실수의 필드를 읽는다
import random
import struct

MULTIPLY = (6, 5)
DIVIDE = (29, 6)
NUMBERS = [-2.5, 0.75, 0.1]
BIG = 2.0 ** 24            # 단정밀도에서 1 을 더해 볼 큰 수
MAX_STEPS = 32             # 승수는 0 이상 32비트로 본다


def multiply(left, right, trace=False):
    total = steps = 0
    product = left * right
    while right:
        if steps == MAX_STEPS:
            raise ValueError(f"{MAX_STEPS}단계 뒤에도 승수가 0 이 아니다: R={right}")
        if right & 1:
            total += left
        left <<= 1
        right >>= 1
        steps += 1
        if trace:
            print(f"    {steps:2d}   {total:4d} {left:4d} {right:4d}   t+L×R = {total + left * right}")
        assert total + left * right == product
    return total


def divide(n, d, trace=False):           # 위 비트부터 내려오며 뺄 수 있으면 뺀다
    q = r = 0
    for k in range(n.bit_length() - 1, -1, -1):
        r = r << 1 | (n >> k & 1)
        take = r >= d
        r, q = r - d * take, q << 1 | take
        if trace:
            print(f"    비트 {k}: {n >> k & 1} 을 내림, {'뺀다' if take else '못 뺀다'} → 몫 {q:b}, 나머지 {r}")
    return q, r


def single(number):                      # 가장 가까운 단정밀도 수로 반올림
    return struct.unpack(">f", struct.pack(">f", number))[0]


def fields(number):
    bits = int.from_bytes(struct.pack(">f", number), "big")
    return bits >> 31, (bits >> 23) & 255, bits & 0x7fffff


def value(sign, exponent, fraction):     # 정규수의 정의로 되돌린다
    return (-1) ** sign * (1 + fraction / 2 ** 23) * 2.0 ** (exponent - 127)


print("[1] {0} × {1}\n    단계    t    L    R\n     0      0 {0:4d} {1:4d}".format(*MULTIPLY))
print(f"    곱 = {multiply(*MULTIPLY, trace=True)}")
print("[2] {} ÷ {}".format(*DIVIDE))
q, r = divide(*DIVIDE, trace=True)
print(f"    {DIVIDE[0]} = {q}×{DIVIDE[1]} + {r}")
print("[3] 수      부호 지수(−127)  가수부    되돌린 값")
for x in NUMBERS:
    s, e, f = fields(x)
    print(f"    {x:<7g} {s}    {e:3d} ({e - 127:3d})  0x{f:06x}  {value(s, e, f):.10g}")
    assert value(s, e, f) == single(x)
one_by_one = single(single(BIG + 1) + 1)
together = single(BIG + single(1 + 1))
print(f"[4] 단정밀도에서 B = {BIG:.0f}: (B+1)+1 = {one_by_one:.0f}, B+(1+1) = {together:.0f}")
tenth = 0.0
for _ in range(10):
    tenth = single(tenth + single(0.1))
print(f"    0.1 을 열 번 더한 값 − 1 = 2^−23 의 {(tenth - 1) * 2 ** 23:g}배")

rng = random.Random(5)
for _ in range(200):
    a, b = rng.randrange(2 ** 16), rng.randrange(1, 2 ** 12)
    assert multiply(a, b) == a * b and divide(a, b) == divmod(a, b)
assert multiply(6, 5) == 30
assert divide(29, 6) == divmod(29, 6) == (4, 5)
assert fields(-2.5) == (1, 128, 0x200000)
assert fields(.75) == (0, 126, 0x400000)
assert together == BIG + 2, "2 를 한꺼번에 더해도 사라졌다"
print("PASS 시프트 곱셈·나눗셈과 IEEE 754 단정밀도")
