# 12주차: WKT 문자열 → 도형 모형(타입 + 평면 좌표 배열) → WKB 바이트열 → 다시 WKT
import re
import struct

WKB_TYPE = {"POINT": 1, "LINESTRING": 2, "POLYGON": 3}
INPUTS = ["POINT(1 2)", "LINESTRING(0 0, 3 4, 6 0)", "POLYGON((0 0, 4 0, 4 3, 0 3, 0 0), (1 1, 2 1, 2 2, 1 1))"]

def ptarray(text):                     # "0 0, 3 4" → 좌표를 한 줄로 편 배열과 점의 수 (POINTARRAY 처럼)
    flat = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", text)]
    assert len(flat) % 2 == 0, "좌표는 x y 쌍이어야 한다"
    return {"npoints": len(flat) // 2, "flat": flat}

def from_wkt(wkt):                     # lwgeom_from_wkt 의 역할
    kind, body = re.fullmatch(r"\s*([A-Z]+)\s*\((.*)\)\s*", wkt).groups()
    if kind == "POLYGON":              # 폴리곤은 고리(ring)의 배열, 고리는 닫혀 있어야 한다
        rings = [ptarray(r) for r in re.findall(r"\(([^()]*)\)", body)]
        assert all(r["flat"][:2] == r["flat"][-2:] for r in rings), "닫히지 않은 고리"
        return {"type": kind, "rings": rings}
    return {"type": kind, "points": ptarray(body)}

def to_wkb(g):                         # 바이트 순서 1바이트(1 = 리틀 엔디언) + 타입 + 개수 + double 좌표
    out = struct.pack("<BI", 1, WKB_TYPE[g["type"]])
    arrays = g["rings"] if g["type"] == "POLYGON" else [g["points"]]
    if g["type"] == "POLYGON":
        out += struct.pack("<I", len(arrays))
    for pa in arrays:
        if g["type"] != "POINT":
            out += struct.pack("<I", pa["npoints"])
        out += struct.pack(f"<{len(pa['flat'])}d", *pa["flat"])
    return out

def from_wkb(b):                       # lwgeom_from_wkb 의 역할: 머리를 읽고 타입에 따라 갈라진다
    order, code = struct.unpack_from("<BI", b)
    kind, pos = {v: k for k, v in WKB_TYPE.items()}[code], 5
    def read_pa(n):
        nonlocal pos
        flat = list(struct.unpack_from(f"<{2 * n}d", b, pos))
        pos += 16 * n
        return {"npoints": n, "flat": flat}
    def count():
        nonlocal pos
        pos += 4
        return struct.unpack_from("<I", b, pos - 4)[0]
    if kind == "POINT":
        return {"type": kind, "points": read_pa(1)}
    if kind == "LINESTRING":
        return {"type": kind, "points": read_pa(count())}
    return {"type": kind, "rings": [read_pa(count()) for _ in range(count())]}

def to_wkt(g):                         # lwgeom_to_wkt 의 역할
    fmt = lambda pa: ",".join(f"{x:g} {y:g}" for x, y in zip(pa["flat"][::2], pa["flat"][1::2]))
    if g["type"] == "POLYGON":
        return "POLYGON(" + ",".join(f"({fmt(r)})" for r in g["rings"]) + ")"
    return f"{g['type']}({fmt(g['points'])})"

def gbox(g):                           # 경계 상자: 모든 좌표의 최소·최대
    flat = [v for pa in (g.get("rings") or [g["points"]]) for v in pa["flat"]]
    return min(flat[::2]), min(flat[1::2]), max(flat[::2]), max(flat[1::2])

print("WKT                                    점   WKB 바이트  상자")
sizes = []
for wkt in INPUTS:
    g = from_wkt(wkt)
    wkb = to_wkb(g)
    sizes.append(len(wkb))
    n = sum(pa["npoints"] for pa in (g.get("rings") or [g["points"]]))
    print(f"{to_wkt(g)[:38]:38s} {n:2d} {len(wkb):8d}    {gbox(g)}")
    assert from_wkb(wkb) == g and to_wkt(from_wkb(wkb)) == to_wkt(g)
point_hex = to_wkb(from_wkt("POINT(1 2)")).hex().upper()
print("POINT(1 2) 의 WKB:", point_hex)
assert point_hex == "0101000000000000000000F03F0000000000000040"
assert sizes == [21, 57, 161] and gbox(from_wkt(INPUTS[2])) == (0.0, 0.0, 4.0, 3.0)
print("PASS WKT→모형→WKB→모형→WKT 왕복 일치 · WKB 21·57·161바이트 · 폴리곤 상자 (0, 0, 4, 3)")
