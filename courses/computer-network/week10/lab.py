# 10주차 · TTL 추적, IPv4 단편화와 복원, 헤더 체크섬
ROUTERS, TTLS = 2, [1, 2, 3]              # 경로의 라우터 수, 시험할 초기 TTL
LENGTH, HEADER = 4000, 20                 # 원래 패킷의 전체 길이와 헤더 (B)
MTUS = [1500, 620]                        # 차례로 지나는 링크의 MTU (B)
LOST = None                               # 잃어버릴 단편의 번호 (0부터, 없으면 None)


def outcome(ttl, routers):
    return ("drop", ttl) if ttl <= routers else ("arrive", ttl - routers)


def trace(ttl, routers):                  # 라우터마다 1 씩 줄이며 따라간다
    log = []
    for hop in range(1, routers + 1):
        ttl -= 1
        log.append(f"R{hop}:{ttl}")
        if ttl == 0:
            return log, ("drop", hop)
    return log, ("arrive", ttl)


print(f"라우터 {ROUTERS}대를 지나는 TTL")
for ttl in TTLS:
    log, result = trace(ttl, ROUTERS)
    text = f"R{result[1]} 에서 폐기, ICMP 시간 초과" if result[0] == "drop" else f"도착, 남은 TTL {result[1]}"
    print(f"  초기 {ttl}: {' '.join(log)} → {text}")
    assert result == outcome(ttl, ROUTERS)      # 한 홉씩 추적한 결과와 식이 같다


def fragment(piece, mtu):                 # 조각 = (오프셋(8B 단위), 데이터 길이, MF)
    offset, size, more = piece
    if size + HEADER <= mtu:
        return [piece]
    unit = (mtu - HEADER) // 8 * 8        # 마지막이 아닌 단편의 데이터는 8의 배수
    return [(offset + start // 8, min(unit, size - start), 1 if start + unit < size else more)
            for start in range(0, size, unit)]


def reassemble(pieces):                   # 0 부터 MF=0 조각의 끝까지 빈틈이 없어야 한다
    end = next((o * 8 + size for o, size, more in pieces if more == 0), None)
    covered = 0
    for offset, size, _ in sorted(pieces):
        if offset * 8 != covered:
            return f"미완성: 바이트 {covered} 부터 와야 하는데 다음 단편은 {offset * 8} 부터다"
        covered += size
    return f"완성: {covered}B" if covered == end else f"미완성: 받은 끝 {covered}B, 마지막 단편 없음"


print(f"\n전체 {LENGTH}B 패킷의 단편화")
pieces = [(0, LENGTH - HEADER, 0)]
for mtu in MTUS:
    pieces = [part for piece in pieces for part in fragment(piece, mtu)]
    print(f"  MTU {mtu}B 뒤: {len(pieces)}개")
    for i, (offset, size, more) in enumerate(pieces):
        print(f"    {i}: 오프셋 {offset:3d} (바이트 {offset * 8:4d}~{offset * 8 + size - 1:4d}) 데이터 {size:4d}B MF={more}")
    assert all(size + HEADER <= mtu for _, size, _ in pieces)
assert sum(size for _, size, _ in pieces) == LENGTH - HEADER and [m for *_, m in pieces].count(0) == 1
received = [p for i, p in enumerate(pieces) if i != LOST]
print(f"  수신한 단편 {len(received)}개를 거꾸로 받아 복원 → {reassemble(received[::-1])}")
print(f"  단편마다 1% 를 잃으면 모두 도착할 확률 {0.99 ** len(pieces):.1%}")


def checksum(words):                      # 16비트 1의 보수 합을 뒤집는다
    total = sum(words)
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return total ^ 0xFFFF


def header(ttl, check=0):                 # 길이 4000, TCP(6), 192.0.2.10 → 198.51.100.7
    return [0x4500, 4000, 0x1234, 0, ttl << 8 | 6, check, 0xC000, 0x020A, 0xC633, 0x6407]


print("\n헤더 체크섬: " + ", ".join(f"TTL {t} → 0x{checksum(header(t)):04x}" for t in (64, 63, 62)))
assert all(checksum(header(t, checksum(header(t)))) == 0 for t in (64, 63, 62))     # 수신자의 검사
assert [outcome(ttl, 2) for ttl in (1, 2, 3)] == [("drop", 1), ("drop", 2), ("arrive", 1)]
print(f"PASS TTL {len(TTLS)}가지를 추적하고, 단편 {len(pieces)}개의 오프셋과 체크섬을 확인했다")
