# 11주차: geometry 값의 디스크 표현(GSERIALIZED v2) 머리 8바이트와 typmod 를 직접 조립하고 다시 읽는다
import struct

POINTTYPE, LINETYPE = 1, 2
G2FLAG_Z, G2FLAG_M, G2FLAG_BBOX, G2FLAG_VER_0 = 0x01, 0x02, 0x04, 0x40
GEOMS = [("POINT", [(127.1, 37.5)], 4326), ("LINESTRING", [(0, 0), (127.1, 5), (3, 8.3)], 5186)]

def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]

def float_down(x):                     # x 이하인 가장 큰 float4 (상자가 도형보다 작아지면 안 된다)
    f = f32(x)
    if f <= x:
        return f
    bits, = struct.unpack("<I", struct.pack("<f", f))
    return struct.unpack("<f", struct.pack("<I", bits - 1 if f > 0 else bits + 1))[0]

def float_up(x):                       # x 이상인 가장 작은 float4
    return -float_down(-x)

def serialize(kind, pts, srid):
    gtype = POINTTYPE if kind == "POINT" else LINETYPE
    need_bbox = not (gtype == POINTTYPE or len(pts) <= 2)      # 점과 두 점짜리 선은 상자를 저장하지 않는다
    gflags = G2FLAG_VER_0 | (G2FLAG_BBOX if need_bbox else 0)
    body = b""
    if need_bbox:                      # float4 네 개: xmin, xmax, ymin, ymax
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        body += struct.pack("<4f", float_down(min(xs)), float_up(max(xs)), float_down(min(ys)), float_up(max(ys)))
    body += struct.pack("<II", gtype, len(pts)) + b"".join(struct.pack("<dd", *p) for p in pts)
    srid3 = bytes([(srid & 0x1F0000) >> 16, (srid & 0xFF00) >> 8, srid & 0xFF])   # SRID 21비트를 3바이트에
    size = 8 + len(body)
    return struct.pack("<I", size << 2) + srid3 + bytes([gflags]) + body          # 길이 워드는 varlena 4바이트 헤더

def dump_header(g):                    # 11주 시연 함수 ST_DumpHeader 가 하는 일
    size = struct.unpack_from("<I", g)[0] >> 2
    srid = (g[4] << 16) | (g[5] << 8) | g[6]
    off = 8 + (16 if g[7] & G2FLAG_BBOX else 0)
    gtype, npoints = struct.unpack_from("<II", g, off)
    box = struct.unpack_from("<4f", g, 8) if g[7] & G2FLAG_BBOX else None
    return {"size": size, "srid": srid, "gflags": g[7], "type": gtype, "npoints": npoints, "box": box}

def typmod(gtype, srid, has_z=0, has_m=0):          # geometry(Point,4326) 의 괄호 안이 정수 하나로 접힌다
    return ((srid & 0x1FFFFF) << 8) | ((gtype & 0x3F) << 2) | (has_z << 1) | has_m

print("도형        바이트  머리 8바이트(hex)   gflags  SRID  상자")
headers = []
for kind, pts, srid in GEOMS:
    g = serialize(kind, pts, srid)
    h = dump_header(g)
    headers.append(h)
    box = "없음" if h["box"] is None else "(%.1f, %.6f, %.1f, %.6f)" % h["box"]
    print(f"{kind:11s} {len(g):5d}  {g[:8].hex():18s} 0x{h['gflags']:02x}  {h['srid']:5d}  {box}")
    assert h["size"] == len(g) and h["srid"] == srid and h["npoints"] == len(pts)
tm = typmod(POINTTYPE, 4326)
print(f"float4(127.1) = {f32(127.1):.6f} (127.1 보다 작다) → 상자의 xmax 는 한 칸 위 {float_up(127.1):.6f}")
print(f"typmod(Point, 4326) = {tm} = 0x{tm:08x} → SRID {(tm & 0x0FFFFF00) >> 8}, 타입 {(tm & 0xFC) >> 2}")
assert [h["size"] for h in headers] == [32, 80] and [h["gflags"] for h in headers] == [0x40, 0x44]
assert f32(127.1) < 127.1 < headers[1]["box"][1] and headers[1]["box"][3] >= 8.3   # 단순 변환은 안쪽으로 줄어든다
assert headers[1]["box"][0] == 0.0 and headers[1]["box"][2] == 0.0
assert tm == 1107460
print("PASS POINT 32바이트(gflags 0x40)·LINESTRING 80바이트(0x44, 상자는 바깥쪽으로 올림)·typmod 1107460")
