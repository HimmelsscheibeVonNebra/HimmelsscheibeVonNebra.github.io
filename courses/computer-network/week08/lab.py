# 8주차 · 중간 평가 도구: 직렬화 시간, VLAN 전달 범위, CRC 검산
PAYLOAD, MBPS = 100, 1                    # 페이로드(B)와 링크 속도(Mbit/s)
DISTANCE_M, SPEED = 200_000, 200_000_000  # 거리(m)와 전파 속도(m/s)
VLANS = {10: {1, 2}, 20: {3, 4}}          # VLAN → 포트
INGRESS, LEARNED = 1, None                # 들어온 포트, 목적지를 배운 포트 (모르면 None)
CODEWORD, GENERATOR = 0b1101001, 0b1011   # 5주차의 전송어와 생성 다항식
FLIP = 0b0000000                          # 뒤집을 비트 (1 인 자리가 뒤집힌다)


def serialization_us(payload_bytes, megabits_per_second):
    frame_bytes = 18 + max(46, payload_bytes)
    return frame_bytes * 8 / megabits_per_second


def outgoing_ports(ingress, vlan, learned_port=None):
    if learned_port is None:
        return vlan - {ingress}
    return {learned_port} & (vlan - {ingress})


def remainder(bits, polynomial):
    while bits.bit_length() >= polynomial.bit_length():
        bits ^= polynomial << (bits.bit_length() - polynomial.bit_length())
    return bits


print("[물리] 한 프레임의 시간")
padding = max(0, 46 - PAYLOAD)
frame = 14 + PAYLOAD + padding + 4
wire = serialization_us(PAYLOAD, MBPS)
propagation = DISTANCE_M / SPEED * 1e6
print(f"  헤더 14B + 페이로드 {PAYLOAD}B + 패딩 {padding}B + FCS 4B = {frame}B")
print(f"  직렬화 {frame * 8}비트 / {MBPS} Mbit/s = {wire:.1f} μs")
print(f"  전파 {DISTANCE_M / 1000:.0f} km = {propagation:.1f} μs")
print(f"  첫 비트 도착 {propagation:.1f} μs, 마지막 비트 도착 {wire + propagation:.1f} μs")
print(f"  정지-대기 이용률 {wire / (wire + 2 * propagation):.1%}")
assert abs(wire * MBPS / 8 - frame) < 1e-9          # 시간에서 길이를 거꾸로 구한다

print("[링크] 전달 범위")
number, vlan = next((v, ports) for v, ports in VLANS.items() if INGRESS in ports)
out = outgoing_ports(INGRESS, vlan, LEARNED)
kind = "모르는 목적지, 플러딩" if LEARNED is None else f"포트 {LEARNED} 에서 배운 목적지"
print(f"  VLAN {number} 의 포트 {sorted(vlan)}, 들어온 포트 {INGRESS}")
print(f"  {kind} → 나가는 포트 {sorted(out)}")
print(f"  판서 예제 3, 포트 2 → A(포트 1 에서 학습): 나가는 포트 {sorted(outgoing_ports(2, VLANS[10], 1))}")
others = set().union(*(ports for v, ports in VLANS.items() if v != number))
assert not out & others and INGRESS not in out      # 다른 VLAN 과 들어온 포트로는 나가지 않는다

print("[오류] CRC 검사")
received = CODEWORD ^ FLIP
r = remainder(received, GENERATOR)
flipped = [i for i in range(7) if FLIP >> i & 1]
print(f"  전송어 {CODEWORD:07b}, 뒤집은 자리 {flipped} → 수신 {received:07b}")
print(f"  나머지 {r:03b} → {'오류 검출, 폐기' if r else '통과'}")
assert r == remainder(FLIP, GENERATOR)              # 나머지는 오류 무늬만으로 정해진다

assert serialization_us(100, 1) == 944
assert serialization_us(30, 2) == 256
assert serialization_us(100, 2) == 472
assert outgoing_ports(1, {1, 2}) == {2}
assert outgoing_ports(1, {1, 2, 5}) == {2, 5}
assert outgoing_ports(1, {1, 2, 5}, 2) == {2}
print("PASS 기본 이더넷 직렬화 시간과 VLAN 전달 범위, CRC 나머지를 확인했다")
