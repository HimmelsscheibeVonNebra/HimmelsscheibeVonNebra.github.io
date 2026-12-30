# 2주차 · 캡슐화: 계층마다 헤더를 붙이고 다시 벗긴다
PAYLOAD = 100                              # 계층별로 추적할 응용 데이터 (B)
SIZES = [0, 1, 6, 7, 10, 50, 100, 536, 1000]
TOTAL = 1_000_000                          # 나누어 보낼 전체 데이터 (B)
ETH, IP, TCP, FCS, MIN = 14, 20, 20, 4, 46  # 헤더, FCS, 이더넷 최소 페이로드 (B)


def frame(payload):
    return ETH + max(MIN, IP + TCP + payload) + FCS


def encapsulate(data):                     # 실제 바이트열을 만든다. IP 헤더의 2~3번 바이트가 전체 길이다
    segment = b"T" * TCP + data
    length = IP + len(segment)
    packet = b"I" * 2 + length.to_bytes(2, "big") + b"I" * (IP - 4) + segment
    padding = b"\0" * max(0, MIN - len(packet))
    return b"E" * ETH + packet + padding + b"F" * FCS


def decapsulate(raw):                      # 링크 계층은 패딩을 모르고, IP 가 전체 길이로 잘라 낸다
    body = raw[ETH:-FCS]
    length = int.from_bytes(body[2:4], "big")
    packet = body[:length]
    return packet[IP + TCP:]


print(f"응용 데이터 {PAYLOAD}B 의 캡슐화")
size = PAYLOAD
print(f"  응용 데이터             {size:5d}B")
for name, extra in [("TCP 헤더     → 세그먼트", TCP), ("IPv4 헤더    → 패킷", IP)]:
    size += extra
    print(f"  +{extra:3d}B {name} {size:5d}B")
pad = max(0, MIN - size)
print(f"  +{pad:3d}B 패딩")
size += pad + ETH + FCS
print(f"  +{ETH + FCS:3d}B 이더넷 헤더와 FCS → 프레임 {size}B")
assert size == frame(PAYLOAD)

print("\n데이터  IP 길이  패딩  프레임   효율   복원")
for p in SIZES:
    data = bytes(65 + i % 26 for i in range(p))
    raw = encapsulate(data)
    restored = decapsulate(raw)
    print(f"{p:5d} {IP + TCP + p:7d} {max(0, MIN - IP - TCP - p):6d} {len(raw):7d} {p / len(raw):7.1%} {len(restored):5d}B")
    assert len(raw) == frame(p)            # 식과 실제 바이트 수가 같다
    assert restored == data, f"{p}B 를 보냈는데 {len(restored)}B 를 복원했다"

print(f"\n{TOTAL}B 를 나누어 보내기")
for chunk in (100, 1000, 1460):
    full, rest = divmod(TOTAL, chunk)
    total = full * frame(chunk) + (frame(rest) if rest else 0)
    print(f"  {chunk:4d}B 씩: 프레임 {full + (rest > 0):5d}개, 합계 {total}B, 효율 {TOTAL / total:.1%}")

print("\n링크 3개를 지나는 동안 (라우터 2대)")
hops = ["송신자", "라우터1", "라우터2", "수신자"]
for i in range(3):
    print(f"  링크 {i + 1}: MAC {hops[i]} → {hops[i + 1]}, IP 송신자 → 수신자, TTL {64 - i}")

assert (frame(100), frame(0), frame(10)) == (158, 64, 68)
print(f"PASS 데이터 {PAYLOAD}B 는 프레임 {size}B 가 되고, 전체 길이 필드로 패딩을 떼어 냈다")
