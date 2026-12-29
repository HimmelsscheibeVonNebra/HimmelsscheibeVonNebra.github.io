# 15주차 실습: 첫 일치(first-match) 패킷 필터 규칙 평가기
from ipaddress import ip_address, ip_network

ANY = "0.0.0.0/0"
# (동작, 프로토콜, 출발지, 목적지, 목적지 포트)  None 은 "아무 값"
RULES = [
    ("허용", "tcp", ANY, "203.0.113.10/32", 443),            # 0 웹 서버 공개
    ("허용", "tcp", "198.51.100.0/24", "203.0.113.0/24", 22),  # 1 관리망에서만 SSH
    ("거부", "tcp", ANY, "203.0.113.0/24", 22),              # 2 그 밖의 SSH
    ("허용", "udp", "203.0.113.0/24", ANY, 53),              # 3 내부에서 나가는 DNS 질의
    ("거부", None, "192.0.2.66/32", ANY, None),              # 4 차단 목록의 주소
]
DEFAULT = "거부"                                              # 어느 규칙에도 맞지 않으면
PACKETS = [
    ("tcp", "192.0.2.10", "203.0.113.10", 443),
    ("tcp", "198.51.100.7", "203.0.113.20", 22),
    ("tcp", "192.0.2.10", "203.0.113.20", 22),
    ("udp", "203.0.113.20", "192.0.2.53", 53),
    ("tcp", "192.0.2.66", "203.0.113.10", 443),
    ("tcp", "192.0.2.10", "203.0.113.10", 80),
    ("udp", "192.0.2.10", "203.0.113.20", 53),
    ("tcp", "192.0.2.66", "203.0.113.20", 22),
]


def matches(rule, packet):
    _, proto, src, dst, port = rule
    p_proto, p_src, p_dst, p_port = packet
    return (proto in (None, p_proto) and ip_address(p_src) in ip_network(src)
            and ip_address(p_dst) in ip_network(dst) and port in (None, p_port))


def decide(rules, packet):
    """위에서부터 보다가 처음 맞는 규칙의 동작을 따른다."""
    for number, rule in enumerate(rules):
        if matches(rule, packet):
            return rule[0], number
    return DEFAULT, "기본"


def evaluate(title, rules):
    print(title)
    print("  프로토콜 출발지        목적지          포트  규칙  판정")
    out = []
    for packet in PACKETS:
        action, number = decide(rules, packet)
        out.append(action)
        print(f"  {packet[0]:<6}   {packet[1]:<13} {packet[2]:<14} {packet[3]:>4}  {number!s:<4}  {action}")
    return out


first = evaluate("원래 순서", RULES)
assert first == ["허용", "허용", "거부", "허용", "허용", "거부", "거부", "거부"]
assert decide(RULES, PACKETS[4]) == ("허용", 0)          # 차단 목록의 주소가 규칙 0 에 먼저 걸려 통과한다
used = {decide(RULES, p)[1] for p in PACKETS}
print("  한 번도 선택되지 않은 규칙:", [i for i in range(len(RULES)) if i not in used])
assert 4 not in used

fixed = [RULES[4]] + RULES[:4]                           # 차단 규칙을 맨 위로
second = evaluate("\n차단 규칙을 맨 위로 옮긴 순서", fixed)
changed = [i for i in range(len(PACKETS)) if first[i] != second[i]]
print("  판정이 바뀐 패킷 번호:", changed)
assert changed == [4] and second[4] == "거부"
assert decide(fixed, PACKETS[5]) == ("거부", "기본")     # 기본 거부: 열어 준 것만 통과
print(f"PASS 패킷 8개 중 허용 {first.count('허용')}개 -> 규칙 순서를 고치면 {second.count('허용')}개, 바뀐 패킷은 4번")
