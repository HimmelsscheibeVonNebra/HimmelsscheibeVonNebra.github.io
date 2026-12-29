# 7주차 · 속성 폐포, 후보 키, 최소 덮개
from itertools import combinations

R = "ABCDE"
F = [("A", "BC"), ("CD", "E"), ("B", "D"), ("E", "A")]    # (결정자, 종속자) — A→BC, CD→E, B→D, E→A
G = [("A", "BC"), ("B", "C"), ("A", "B"), ("AB", "C")]    # 최소 덮개를 구할 집합


def closure(attrs, fds, trace=False):
    """attrs 의 폐포: 왼쪽이 모두 들어 있는 종속의 오른쪽을 더는 늘지 않을 때까지 더한다."""
    result = set(attrs)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if set(lhs) <= result and not set(rhs) <= result:
                result |= set(rhs)
                changed = True
                if trace:
                    print(f"    {lhs}→{rhs} 적용: {''.join(sorted(result))}")
    return result


def candidate_keys(schema, fds):
    keys = []
    for size in range(1, len(schema) + 1):                # 작은 집합부터 보므로 최소성이 보장된다
        for attrs in combinations(schema, size):
            if closure(attrs, fds) == set(schema) and not any(set(k) <= set(attrs) for k in keys):
                keys.append("".join(attrs))
    return keys


def implies(fds, lhs, rhs):                               # F ⊨ lhs→rhs  ⇔  rhs ⊆ lhs⁺
    return set(rhs) <= closure(lhs, fds)


def minimal_cover(fds):
    cover = [(l, a) for l, r in fds for a in r]           # 1. 오른쪽을 속성 하나로 쪼갠다
    for i, (lhs, a) in enumerate(cover):                  # 2. 왼쪽에서 불필요한 속성을 뺀다
        for x in lhs:
            shorter = cover[i][0].replace(x, "")
            if shorter and implies(cover, shorter, a):
                cover[i] = (shorter, a)
    cover = list(dict.fromkeys(cover))                    #    같아진 종속을 한 번만 남긴다
    for fd in list(cover):                                # 3. 나머지로 유도되는 종속을 뺀다
        rest = [g for g in cover if g != fd]
        if implies(rest, *fd):
            cover = rest
    return cover


print("R(ABCDE), F = {A→BC, CD→E, B→D, E→A}")
print("  B⁺ 계산:")
b_plus = closure("B", F, trace=True)
print("  A⁺ 계산:")
a_plus = closure("A", F, trace=True)
for x in ["B", "CD", "BC", "AD"]:
    print(f"  {x}⁺ = {''.join(sorted(closure(x, F)))}")
keys = candidate_keys(R, F)
prime = sorted(set("".join(keys)))
print("후보 키:", keys, " 주요 속성:", prime)
print("F ⊨ BC→E ?", implies(F, "BC", "E"), "  F ⊨ B→E ?", implies(F, "B", "E"))
cover = minimal_cover(G)
print("G = {A→BC, B→C, A→B, AB→C} 의 최소 덮개:", [f"{l}→{r}" for l, r in cover])

assert b_plus == set("BD") and a_plus == set(R)
assert keys == ["A", "E", "BC", "CD"] and prime == list("ABCDE")
assert implies(F, "BC", "E") and not implies(F, "B", "E")
assert cover == [("A", "B"), ("B", "C")]
for lhs, rhs in G:                                        # 최소 덮개와 원래 집합은 서로를 함의한다(동치)
    assert implies(cover, lhs, rhs)
assert all(implies(G, l, r) for l, r in cover)
print("PASS 후보 키 4개(A, E, BC, CD), 최소 덮개 {A→B, B→C}")
