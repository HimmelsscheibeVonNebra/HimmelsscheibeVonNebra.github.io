def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from ipaddress import ip_address, ip_network
routes = [ip_network(item) for item in ('0.0.0.0/0', '192.0.2.0/24', '192.0.2.64/26')]
def route(address): return max((net for net in routes if ip_address(address) in net), key=lambda net: net.prefixlen).prefixlen
check(route('192.0.2.100'), 26)
check(route('192.0.2.128'), 24)
check(route('198.51.100.1'), 0)
