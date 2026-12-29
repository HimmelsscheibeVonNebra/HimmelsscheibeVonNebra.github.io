# 2주차 실습: SQLite varint (src/util.c 의 sqlite3PutVarint / sqlite3GetVarint 모형)
# 1~9바이트. 앞의 8바이트는 하위 7비트만 쓰고 최상위 비트가 "계속" 표시다.
# 9번째 바이트는 8비트를 모두 값으로 쓴다. 높은 자리가 먼저 온다.
VALUES = [0, 1, 127, 128, 256, 16383, 16384, 0x12345678, 2**56 - 1, 2**56, 2**64 - 1]


def put_varint(v):
    assert 0 <= v < 2**64
    if v >> 56:                      # 9바이트: 마지막 바이트가 하위 8비트 전체
        out = [v & 0xFF]
        v >>= 8
        for _ in range(8):
            out.append((v & 0x7F) | 0x80)
            v >>= 7
        return bytes(reversed(out))
    out = [v & 0x7F]                 # 마지막 바이트는 계속 비트가 0
    v >>= 7
    while v:
        out.append((v & 0x7F) | 0x80)
        v >>= 7
    return bytes(reversed(out))


def get_varint(buf, pos=0):
    """(값, 읽은 바이트 수)를 돌려준다."""
    v = 0
    for i in range(8):
        b = buf[pos + i]
        v = (v << 7) | (b & 0x7F)
        if b < 0x80:
            return v, i + 1
    return (v << 8) | buf[pos + 8], 9


def varint_len(v):
    n = 1
    while v >> 7 and n < 9:
        v >>= 7
        n += 1
    return n


print(f"{'값':>22}  {'길이':>2}  바이트")
for v in VALUES:
    enc = put_varint(v)
    dec, n = get_varint(enc)
    print(f"{v:>22}  {len(enc):>4}  {enc.hex(' ')}")
    assert (dec, n) == (v, len(enc)) and varint_len(v) == len(enc)

# btreeInt.h 머리 주석의 예
assert get_varint(bytes([0x81, 0x00])) == (0x80, 2)
assert get_varint(bytes([0x82, 0x00])) == (0x100, 2)
assert get_varint(bytes([0x80, 0x7F])) == (0x7F, 2)          # 가장 짧은 꼴이 아니어도 읽힌다
assert get_varint(bytes([0x81, 0x91, 0xD1, 0xAC, 0x78])) == (0x12345678, 5)
assert get_varint(bytes([0x81, 0x81, 0x81, 0x81, 0x01])) == (0x10204081, 5)
assert put_varint(127) == b"\x7f" and put_varint(128) == b"\x81\x00"
assert len(put_varint(2**56 - 1)) == 8 and len(put_varint(2**56)) == 9
assert put_varint(2**64 - 1) == b"\xff" * 9

# 이어 붙은 varint 두 개: 셀 머리(페이로드 길이, rowid)를 읽는 방식
buf = put_varint(300) + put_varint(2)
a, n1 = get_varint(buf)
b, n2 = get_varint(buf, n1)
print("연속 해독:", buf.hex(" "), "->", (a, b), "길이", (n1, n2))
assert (a, b, n1, n2) == (300, 2, 2, 1)
print("PASS varint 11개 값 왕복, 경계 127/128 과 2^56 에서 길이 1→2, 8→9")
