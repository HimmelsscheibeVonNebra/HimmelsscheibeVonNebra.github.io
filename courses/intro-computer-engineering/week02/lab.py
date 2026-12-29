# 2주차 실습: 고정 폭 정수(2의 보수, 캐리·오버플로)와 부동소수점 비트 구조
import struct

BITS = 8
ADDITIONS = [(120, 20), (200, 100), (5, -9), (250, 10)]   # 바꿔 볼 덧셈
MASK = (1 << BITS) - 1

def encode(value):
    """정수를 BITS 폭의 비트 패턴(부호 없는 수)으로 만든다."""
    return value & MASK

def decode_signed(pattern):
    """최상위 비트의 자리값을 음수로 읽는다."""
    return pattern - (1 << BITS) if pattern >> (BITS - 1) else pattern

def add(a, b):
    """BITS 폭 덧셈. (결과 패턴, 캐리 C, 부호 오버플로 V)"""
    pa, pb = encode(a), encode(b)
    total = pa + pb
    result = total & MASK
    carry = total >> BITS
    sa, sb, sr = pa >> (BITS - 1), pb >> (BITS - 1), result >> (BITS - 1)
    overflow = int(sa == sb and sr != sa)
    return result, carry, overflow

print("[1] 8비트 2의 보수")
for v in (13, -13, -1, -(1 << BITS - 1), (1 << BITS - 1) - 1):
    p = encode(v)
    assert decode_signed(p) == v
    print(f"  {v:>5} → {p:08b} (0x{p:02X})")

print("[2] 8비트 덧셈: 패턴은 하나, 해석은 둘")
print("    a +  b     패턴      부호없음 부호있음 C V")
for a, b in ADDITIONS:
    r, c, v = add(a, b)
    print(f"  {a:>4} + {b:>3}  {r:08b}  {r:>7} {decode_signed(r):>8} {c} {v}")

if BITS == 8:
    assert add(120, 20) == (0b10001100, 0, 1) and decode_signed(0b10001100) == -116
    assert add(200, 100) == (44, 1, 0) and add(250, 10) == (4, 1, 0)
    assert decode_signed(add(5, -9)[0]) == -4

def float_fields(x):
    """binary32의 (32비트 값, 부호, 지수 필드, 가수 필드)"""
    word = struct.unpack(">I", struct.pack(">f", x))[0]
    return word, word >> 31, (word >> 23) & 0xFF, word & 0x7FFFFF

print("[3] binary32 필드")
for x in (5.75, -2.5, 0.1):
    word, s, e, f = float_fields(x)
    value = (-1) ** s * (1 + f / 2 ** 23) * 2.0 ** (e - 127)
    print(f"  {x:>5}  0x{word:08X}  부호={s} 지수={e}(실제 {e - 127:+d}) 가수=0x{f:06X}  복원={value!r}")

print("[4] 0.1 + 0.2 =", repr(0.1 + 0.2), "| 0.3 =", repr(0.3))
assert float_fields(5.75)[0] == 0x40B80000 and float_fields(-2.5)[0] == 0xC0200000
assert 0.1 + 0.2 != 0.3 and abs(0.1 + 0.2 - 0.3) < 1e-15
assert 2.0 ** 53 + 1 == 2.0 ** 53
print("PASS 2의 보수·캐리/오버플로 4건과 binary32 필드 검산 완료")
