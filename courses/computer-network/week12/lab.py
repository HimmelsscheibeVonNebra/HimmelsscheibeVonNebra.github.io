# 12주차 · IPv6 주소 축약, 포트 변환표의 역조회, 경로 MTU 탐색
from ipaddress import IPv6Address

ADDRESSES = ["2001:0db8:0:0:0:0:0:1", "2001:0db8:0000:0000:0001:0000:0000:0001", "fe80:0:0:0:200:0:0:1"]
FLOWS = [("192.0.2.10", 5000, "서버1"), ("192.0.2.11", 5000, "서버1")]  # (내부 주소, 내부 포트, 상대)
FIRST_PORT = 41000
KEY_WITH_SERVER = False              # True 면 역조회할 때 상대 서버까지 함께 본다
LINKS = [1500, 1400, 1280]           # 경로를 이루는 링크의 MTU (B)
PACKET, ICMP_ARRIVES, MAX_TRIES = 1500, True, 5


def compress(text):                  # 가장 긴 0 구간(같으면 앞쪽) 하나만 :: 로 바꾼다
    groups = [format(int(g, 16), "x") for g in text.split(":")]
    start, length = 0, 0
    for i in range(8):
        n = 0
        while i + n < 8 and groups[i + n] == "0":
            n += 1
        if n > length:
            start, length = i, n
    if length < 2:
        return ":".join(groups), 0
    return ":".join(groups[:start]) + "::" + ":".join(groups[start + length:]), length


def pick_port(used):                 # 아직 쓰지 않은 가장 작은 외부 포트
    port = FIRST_PORT
    while port in used:
        port += 1
    return port


def path_mtu(size):                  # 막힌 링크의 MTU 를 통보받아 크기를 줄인다
    log = []
    for _ in range(MAX_TRIES):
        blocked = next((i for i, mtu in enumerate(LINKS, 1) if size > mtu), None)
        log.append((size, blocked))
        if blocked is None:
            return size, log
        if ICMP_ARRIVES:
            size = LINKS[blocked - 1]
    return None, log


print("[1] IPv6 주소 축약")
for text in ADDRESSES:
    short, length = compress(text)
    print(f"  {text} → {short} (0 그룹 {length}개 생략)")
    assert short == IPv6Address(text).compressed and IPv6Address(short) == IPv6Address(text)

print("[2] 포트 변환: 나가는 흐름과 역조회")
translations, reverse = {}, {}
for host, port, server in FLOWS:
    outside = pick_port(translations.values())
    translations[host, port] = outside
    key = (outside, server) if KEY_WITH_SERVER else outside
    reverse.setdefault(key, []).append((host, port))
    print(f"  {host}:{port} → 외부 포트 {outside} → {server}")
for key, owners in reverse.items():
    names = ", ".join(f"{h}:{p}" for h, p in owners)
    print(f"  응답 {key} 의 주인: {names}" + ("  ← 충돌" if len(owners) > 1 else ""))

print(f"[3] 경로 MTU 탐색: 링크 {LINKS}, 처음 크기 {PACKET}B")
found, log = path_mtu(PACKET)
for n, (size, blocked) in enumerate(log, 1):
    print(f"  시도 {n}: {size}B → " + (f"링크 {blocked} 앞에서 버려짐" if blocked else "도착"))
print(f"  결과: {found}B" if found else "  결과: 도착하지 못함 (MTU 블랙홀)")

assert compress("2001:0db8:0:0:0:0:0:1")[0] == "2001:db8::1"
assert all(len(owners) == 1 for owners in reverse.values()), "응답의 주인을 하나로 정할 수 없다"
if ICMP_ARRIVES:                     # 독립 검산: 경로 MTU 는 처음 크기와 링크 MTU 의 최솟값
    assert found == min([PACKET] + LINKS) and len(log) <= len(LINKS) + 1
print(f"PASS 주소 {len(ADDRESSES)}개 축약, 매핑 {len(reverse)}개 역조회, 경로 MTU 탐색 " + (f"{found}B" if found else "실패"))
