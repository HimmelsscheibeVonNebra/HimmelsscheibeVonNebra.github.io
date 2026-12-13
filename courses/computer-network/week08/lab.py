def serialization_us(payload_bytes, megabits_per_second):
    frame_bytes = 18 + max(46, payload_bytes)
    return frame_bytes * 8 / megabits_per_second


def outgoing_ports(ingress, vlan, learned_port=None):
    if learned_port is None:
        return vlan - {ingress}
    return {learned_port} & (vlan - {ingress})


assert serialization_us(100, 1) == 944
assert serialization_us(30, 2) == 256
assert serialization_us(100, 2) == 472
assert outgoing_ports(1, {1, 2}) == {2}
assert outgoing_ports(1, {1, 2, 5}) == {2, 5}
assert outgoing_ports(1, {1, 2, 5}, 2) == {2}
print("PASS 기본 이더넷 직렬화 시간과 VLAN 전달 범위")
