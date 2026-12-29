# 11주차 실습: 포트 매핑의 NAT 표, conntrack, MASQUERADE, 내장 DNS (모형)
HOST_IP = "203.0.113.10"               # 호스트의 바깥쪽 주소 (문서용 예시 대역)
BRIDGE_PREFIX = "172.17."

class Nat:
    def __init__(self):
        self.bound, self.dnat, self.conntrack = set(), {}, {}

    def publish(self, proto, host_port, ip, port):
        if (proto, host_port) in self.bound:           # 1) 호스트 포트 예약
            raise OSError(f"호스트 포트 {host_port}/{proto} 는 이미 사용 중")
        self.bound.add((proto, host_port))
        self.dnat[(proto, host_port)] = (ip, port)     # 2) DNAT 규칙

    def inbound(self, packet):                         # PREROUTING: 목적지를 컨테이너로 바꾼다
        proto, src, sport, dst, dport = packet
        if dst != HOST_IP or (proto, dport) not in self.dnat:
            return None
        ip, port = self.dnat[(proto, dport)]
        self.conntrack[(proto, ip, port, src, sport)] = (dst, dport)
        return proto, src, sport, ip, port

    def outbound(self, packet):                        # POSTROUTING
        proto, src, sport, dst, dport = packet
        if (proto, src, sport, dst, dport) in self.conntrack:   # 응답: 기록대로 출발지를 되돌린다
            host, host_port = self.conntrack[(proto, src, sport, dst, dport)]
            return proto, host, host_port, dst, dport
        if src.startswith(BRIDGE_PREFIX) and not dst.startswith(BRIDGE_PREFIX):
            return proto, HOST_IP, sport, dst, dport   # MASQUERADE: 출발지를 호스트 주소로
        return packet

def resolve(name, network):
    """컨테이너 안의 resolv.conf 가 가리키는 내장 DNS(127.0.0.11)의 판단을 흉내 낸다."""
    if network["user_defined"] and name in network["members"]:
        return network["members"][name]
    return "외부 DNS 로 전달"

nat = Nat()
nat.publish("tcp", 8080, "172.17.0.2", 80)
request = ("tcp", "198.51.100.7", 51000, HOST_IP, 8080)
forwarded = nat.inbound(request)
reply = nat.outbound(("tcp", "172.17.0.2", 80, "198.51.100.7", 51000))
print("요청      :", request)
print("DNAT 뒤   :", forwarded)
print("conntrack :", nat.conntrack)
print("응답(복원):", reply)
assert forwarded == ("tcp", "198.51.100.7", 51000, "172.17.0.2", 80)
assert reply == ("tcp", HOST_IP, 8080, "198.51.100.7", 51000)       # 클라이언트는 컨테이너 주소를 모른다
assert nat.inbound(("tcp", "198.51.100.7", 51001, HOST_IP, 8081)) is None   # 규칙 없는 포트
assert nat.inbound(("udp", "198.51.100.7", 51002, HOST_IP, 8080)) is None   # 프로토콜이 다르다

egress = nat.outbound(("tcp", "172.17.0.2", 40000, "192.0.2.50", 443))
print("컨테이너 -> 외부:", egress)
assert egress[1] == HOST_IP and nat.outbound(("tcp", "172.17.0.2", 40001, "172.17.0.3", 5432))[1] == "172.17.0.2"
try:
    nat.publish("tcp", 8080, "172.17.0.3", 80)
    raise AssertionError("포트 충돌을 알아채야 한다")
except OSError as error:
    print("두 번째 -p 8080:80:", error)
nat.publish("tcp", 8081, "172.17.0.3", 80)             # 호스트 포트만 다르면 같은 컨테이너 포트 80 도 된다
print("DNAT 표:", nat.dnat)
assert len(nat.dnat) == 2

DEFAULT_BRIDGE = {"user_defined": False, "members": {"web": "172.17.0.2", "db": "172.17.0.3"}}
APP_NET = {"user_defined": True, "members": {"api": "172.18.0.2", "cache": "172.18.0.3"}}
print("app-net 에서 cache:", resolve("cache", APP_NET), "· 기본 bridge 에서 db:", resolve("db", DEFAULT_BRIDGE))
assert resolve("cache", APP_NET) == "172.18.0.3" and resolve("db", DEFAULT_BRIDGE) == "외부 DNS 로 전달"
assert resolve("example.com", APP_NET) == "외부 DNS 로 전달"
print("PASS 203.0.113.10:8080 -> 172.17.0.2:80 으로 DNAT, 응답은 conntrack 으로 복원, 외부행은 MASQUERADE")
