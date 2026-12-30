# 9주차 · 최장 접두사 일치와 기본 경로가 만드는 라우팅 루프
from ipaddress import ip_address, ip_network

ROUTES = ["0.0.0.0/0", "192.0.2.0/24", "192.0.2.64/26"]      # 경로표 (순서는 결과에 영향이 없어야 한다)
ADDRESSES = ["192.0.2.100", "192.0.2.128", "192.0.2.63", "198.51.100.1"]
TTL = 64                                                     # 라우터 P 에 도착할 때의 TTL
DISCARD = False                                              # 고객 C 가 /24 전체의 폐기 경로를 두는가
LOOP_TARGETS = ["203.0.113.10", "203.0.113.200"]
routes = [ip_network(item) for item in ROUTES]


def longest(address, table):               # 일치하는 경로 중 접두사가 가장 긴 것
    return max((net for net in table if ip_address(address) in net), key=lambda net: net.prefixlen)


def route(address):
    return longest(address, routes).prefixlen


def bits(address, count=32):
    return f"{int(ip_address(address)):032b}"[:count]


def build_trie(table):                     # 접두사의 비트를 따라 내려가는 이진 트리
    root = {}
    for net in table:
        node = root
        for bit in bits(net.network_address, net.prefixlen):
            node = node.setdefault(bit, {})
        node["net"] = net
    return root


def trie_lookup(root, address):            # 내려가면서 마지막으로 만난 경로를 기억한다
    node, best, steps = root, root.get("net"), 0
    for bit in bits(address):
        if bit not in node:
            break
        node, steps = node[bit], steps + 1
        best = node.get("net", best)
    return best, steps


print("경로별 범위")
for net in routes:
    print(f"  {str(net):16s} {net.network_address} ~ {net.broadcast_address} ({net.num_addresses}개)")

trie = build_trie(routes)
print("목적지          마지막 옥텟  일치 후보        선택   트리 걸음")
for address in ADDRESSES:
    matches = [f"/{net.prefixlen}" for net in routes if ip_address(address) in net]
    found, steps = trie_lookup(trie, address)
    print(f"  {address:14s} {bits(address)[24:]}   {' '.join(matches):14s} /{route(address):<4d} {steps}")
    assert found.prefixlen == route(address)          # 트리 조회와 전체 비교가 같다


def forward(target, ttl):                  # 라우터 P 와 고객 C 사이에서 패킷을 추적한다
    tables = {"P": {"0.0.0.0/0": "인터넷", "203.0.113.0/24": "C"},
              "C": {"0.0.0.0/0": "P", "203.0.113.0/26": "내부망"}}
    if DISCARD:
        tables["C"]["203.0.113.0/24"] = "폐기"
    at, path, crossed = "P", ["P"], 0
    while at in tables:
        ttl -= 1
        if ttl == 0:
            return path, crossed, f"{at} 에서 TTL 0, 폐기"
        at = tables[at][str(longest(target, [ip_network(n) for n in tables[at]]))]
        path.append(at)
        crossed += at in tables
    return path, crossed, f"{at} (남은 TTL {ttl})"


print(f"\n기본 경로가 서로를 가리킬 때 (P 도착 TTL {TTL}, C 의 폐기 경로 {'있음' if DISCARD else '없음'})")
for target in LOOP_TARGETS:
    path, crossed, end = forward(target, TTL)
    print(f"  {target:14s} {'→'.join(path[:6] + ['…'] * (len(path) > 6))}  P-C 링크 {crossed}번, 결과: {end}")

assert [longest(a, [ip_network(n) for n in ("0.0.0.0/0", "192.0.2.0/24", "192.0.2.64/26")]).prefixlen
        for a in ("192.0.2.100", "192.0.2.128", "198.51.100.1")] == [26, 24, 0]
print(f"PASS 목적지 {len(ADDRESSES)}개의 최장 접두사를 전체 비교와 트리 조회로 확인했다")
