def hidden_pair(receiver, sender_a, sender_b, links):
    return (
        frozenset((sender_a, receiver)) in links
        and frozenset((sender_b, receiver)) in links
        and frozenset((sender_a, sender_b)) not in links
    )

links = {frozenset("AB"), frozenset("BC")}
assert hidden_pair("B", "A", "C", links)
assert not hidden_pair("B", "A", "C", links | {frozenset("AC")})
print("PASS 두 송신자의 신호 도달 조건")
