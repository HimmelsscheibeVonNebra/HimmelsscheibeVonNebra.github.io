def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"기댓값 {expected!r}, 실제값 {actual!r}")
    print(f"PASS {actual!r}")


from ipaddress import IPv6Address
check(IPv6Address('2001:0db8:0:0:0:0:0:1').compressed, '2001:db8::1')
translations = {('192.0.2.10', 5000): 41000, ('192.0.2.11', 5000): 41001}
check(len(set(translations.values())), 2)
