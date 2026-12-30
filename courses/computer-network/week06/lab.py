# 6주차 · ARP 캐시, VLAN 스위치의 학습, 순환이 만드는 폭주
from ipaddress import ip_address, ip_network

HOST_NET, GATEWAY = ip_network("192.0.2.0/24"), "192.0.2.1"      # 송신자의 서브넷과 라우터
ROUTER_MAC = "02:00:00:00:00:01"
ARP_OWNERS = {"192.0.2.1": ROUTER_MAC}                           # ARP 요청에 답하는 장치
PACKETS = ["198.51.100.7", "203.0.113.9", "192.0.2.2"]           # 차례로 보낼 패킷의 목적지 IP
VLAN = {1: 10, 2: 10, 3: 10, 4: 10}                              # 포트 → VLAN
FRAMES = [(1, "A", "B"), (2, "B", "A"), (3, "C", "B"), (1, "A", "*")]   # (들어온 포트, 출발지, 목적지)
PARALLEL, ROUNDS = 1, 4                                          # 두 스위치 사이의 링크 수


def next_hop(destination):                # 같은 서브넷이면 목적지, 아니면 라우터의 IP
    return destination if ip_address(destination) in HOST_NET else GATEWAY


records = [("request", "192.0.2.1", None), ("reply", "192.0.2.1", "02:00:00:00:00:01")]
cache = {ip: mac for kind, ip, mac in records if kind == "reply"}
assert cache.get("192.0.2.1") == "02:00:00:00:00:01" and cache.get("192.0.2.2") is None

print("ARP: 목적지 IP        다음 홉      캐시    결과")
cache = {}
for destination in PACKETS:
    hop = next_hop(destination)
    state = "적중" if hop in cache else "없음"
    if state == "없음" and hop in ARP_OWNERS:                     # 요청은 브로드캐스트, 응답은 유니캐스트
        cache[hop] = ARP_OWNERS[hop]
    result = f"목적지 MAC {cache[hop]}" if hop in cache else "ARP 응답 없음, 보내지 못함"
    print(f"     {destination:14s} {hop:12s} {state}   {result}")
print(f"     캐시: {cache}")


def switch(table, port, source, target):  # 출발지로 배우고 목적지로 찾는다
    vlan = VLAN[port]
    table[(vlan, source)] = port
    known = table.get((vlan, target))
    members = {p for p, v in VLAN.items() if v == vlan}
    out = {known} if known else members   # 모르는 목적지와 브로드캐스트는 플러딩
    return sorted(out - {port}), "전달" if known else "플러딩"


print("\n스위치: 프레임       나가는 포트       배운 표 (VLAN, MAC) → 포트")
table = {}
for port, source, target in FRAMES:
    out, how = switch(table, port, source, target)
    learned = ", ".join(f"({v},{mac})→{p}" for (v, mac), p in table.items())
    print(f"  포트{port} {source}→{target}  {how} {out}   {learned}")
    assert port not in out and all(VLAN[p] == VLAN[port] for p in out)   # VLAN 을 넘지 않는다


def storm(links, rounds):                 # 받은 사본을 들어온 링크 외의 모든 링크로 다시 보낸다
    copies, history = list(range(links)), []
    for _ in range(rounds):
        history.append(len(copies))
        copies = [out for came in copies for out in range(links) if out != came]
    return history


history = storm(PARALLEL, ROUNDS)
print(f"\n스위치 사이 링크 {PARALLEL}개일 때 브로드캐스트 하나의 사본 수: {history}")
assert history == [PARALLEL * (PARALLEL - 1) ** k for k in range(ROUNDS)]
print(f"PASS 다음 홉 IP 로 ARP 캐시를 찾고, 스위치가 MAC {len(table)}개의 위치를 배웠다")
