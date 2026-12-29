# 3주차 · 고정 길이·가변 길이 레코드와 NULL 비트맵
import struct
from math import ceil

FIXED = "<iih"                      # 학번 4 B, 점수 4 B, 학년 2 B (리틀 엔디언, 패딩 없음)
SCHEMA = ["학번", "이름", "전공", "점수"]   # 가변 길이 레코드의 필드 순서
ROWS = [(2024001, "김하늘", "컴퓨터공학", 91),
        (2024002, "이산", None, 78),
        (2024003, "Park", "수학", None)]
PER_PAGE = 40                       # 레코드 식별자 계산에 쓰는 페이지당 슬롯 수

size = struct.calcsize(FIXED)
print(f"고정 길이 레코드 크기 {size} B, 필드 오프셋 0, 4, 8")
for i in (0, 1, 7):
    print(f"  {i}번 레코드의 시작 위치 = {i} x {size} = {i * size}")
packed = struct.pack(FIXED, 2024001, 91, 3)
assert size == 10 and packed[8:10] == b"\x03\x00"
assert struct.unpack_from("<i", packed, 4)[0] == 91


def encode(row):
    """NULL 비트맵 1바이트 + (정수는 4 B, 문자열은 길이 1 B + UTF-8 바이트)"""
    bitmap, body = 0, b""
    for i, value in enumerate(row):
        if value is None:
            bitmap |= 1 << i
        elif isinstance(value, int):
            body += struct.pack("<i", value)
        else:
            data = value.encode("utf-8")
            body += bytes([len(data)]) + data
    return bytes([bitmap]) + body


def decode(buf, kinds=(int, str, str, int)):
    row, pos = [], 1
    for i, kind in enumerate(kinds):
        if buf[0] >> i & 1:
            row.append(None)
        elif kind is int:
            row.append(struct.unpack_from("<i", buf, pos)[0])
            pos += 4
        else:
            n = buf[pos]
            row.append(buf[pos + 1:pos + 1 + n].decode("utf-8"))
            pos += 1 + n
    return tuple(row)


print()
print("레코드                                   비트맵  길이(B)")
lengths = []
for row in ROWS:
    buf = encode(row)
    assert decode(buf) == row
    lengths.append(len(buf))
    print(f"{str(row):38s} {buf[0]:04b} {len(buf):7d}")

print()
print(f"필드 10개의 NULL 비트맵: {ceil(10 / 8)} 바이트")
for n in (0, 39, 40, 95):
    print(f"  {n}번째 레코드의 식별자 (페이지, 슬롯) = {divmod(n, PER_PAGE)}")
assert lengths[:3] == [35, 16, 17] and divmod(95, PER_PAGE) == (2, 15)
print("PASS 고정 길이 오프셋, 가변 길이 왕복 변환, 레코드 식별자")
