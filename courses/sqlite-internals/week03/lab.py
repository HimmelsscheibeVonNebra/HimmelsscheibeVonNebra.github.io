# 3주차 실습: 여정의 끝 — 리프 셀과 레코드 포맷 해독
# data/sample.db 2번 페이지(테이블 t 의 루트 리프)에서 읽어 온 셀 세 개.
# 테이블 리프 셀 = varint(페이로드 길이) varint(rowid) 페이로드(레코드)
import struct

CELLS = ["080103001768656c6c6f", "0802030017776f726c64", "0a0303001b64626561766572"]
TARGET_ROWID = 2                  # SELECT b FROM t WHERE a = 2


def get_varint(buf, pos):
    v = 0
    for i in range(8):
        v = (v << 7) | (buf[pos + i] & 0x7F)
        if buf[pos + i] < 0x80:
            return v, pos + i + 1
    return (v << 8) | buf[pos + 8], pos + 9


def serial_len(t):
    if t >= 12:
        return (t - 12) // 2
    return [0, 1, 2, 3, 4, 6, 8, 8, 0, 0][t]


def decode_value(t, raw):
    if t == 0:
        return None
    if t in (8, 9):
        return t - 8
    if t == 7:
        return struct.unpack(">d", raw)[0]
    if t <= 6:
        return int.from_bytes(raw, "big", signed=True)
    return raw.decode("utf-8") if t % 2 else raw


def decode_record(rec):
    hdr_size, pos = get_varint(rec, 0)
    types = []
    while pos < hdr_size:
        t, pos = get_varint(rec, pos)
        types.append(t)
    values, body = [], hdr_size
    for t in types:
        n = serial_len(t)
        values.append(decode_value(t, rec[body:body + n]))
        body += n
    return hdr_size, types, values


def encode_record(values):
    types, body = [], b""
    for v in values:
        if v is None:
            types.append(0)
        elif v in (0, 1) and isinstance(v, int):
            types.append(8 + v)
        elif isinstance(v, int):
            t = next(t for t in (1, 2, 3, 4, 5, 6) if -(1 << (8 * serial_len(t) - 1)) <= v < (1 << (8 * serial_len(t) - 1)))
            types.append(t)
            body += v.to_bytes(serial_len(t), "big", signed=True)
        else:
            raw = v.encode("utf-8")
            types.append(13 + 2 * len(raw))
            body += raw
    assert all(t < 128 for t in types), "모형은 1바이트 serial type 만 다룬다"
    return bytes([1 + len(types)] + types) + body


print("rowid  페이로드  헤더  serial types  값")
found = None
for hexcell in CELLS:
    cell = bytes.fromhex(hexcell)
    payload, pos = get_varint(cell, 0)
    rowid, pos = get_varint(cell, pos)
    record = cell[pos:pos + payload]
    hdr, types, values = decode_record(record)
    print(f"{rowid:>5}  {payload:>8}  {hdr:>4}  {str(types):<12}  {values}")
    assert encode_record(values) == record
    if rowid == TARGET_ROWID:
        found = values[1]          # b 는 1번 컬럼. a 는 rowid 의 별칭이라 레코드에는 NULL

print("인코딩 예:", encode_record([None, 300, 1, "ab"]).hex(" "))
assert found == "world"
assert decode_record(bytes.fromhex("030017776f726c64")) == (3, [0, 23], [None, "world"])
assert encode_record([None, 300, 1, "ab"]) == bytes.fromhex("05000209" + "11" + "012c" + "6162")
assert decode_record(encode_record([-1, 70000, 0]))[1:] == ([1, 3, 8], [-1, 70000, 0])
print(f"PASS rowid {TARGET_ROWID} 의 레코드에서 b = {found!r} 를 꺼냈다")
