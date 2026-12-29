# 4주차: 정규 표현식 → 톰프슨 ε-NFA → 부분집합 구성 DFA. 표준 re 모듈과 대조한다.
import re
from itertools import product

SIGMA = "01"
REGEXES = ["(0|1)*1(0|1)", "(1|01*0)*", "(01|1)*", "0*1*"]   # 문법: 문자, |, 접합, *, 괄호


def thompson(text):
    """재귀 하강으로 읽으며 (시작, 수락) 조각을 잇는다. edges = [(출발, 기호 또는 "", 도착)]."""
    edges, pos, count = [], 0, 0
    peek = lambda: text[pos:pos + 1]

    def new_pair(*eps):                # 새 상태 count, count+1 을 만들고 ε 간선을 단다
        nonlocal count
        count += 2
        edges.extend((p, "", r) for p, r in eps)
        return count - 2, count - 1

    def union():                       # union → concat ('|' concat)*
        nonlocal pos
        s, a = concat()
        while peek() == "|":
            pos += 1
            s2, a2 = concat()
            s, a = new_pair((count, s), (count, s2), (a, count + 1), (a2, count + 1))
        return s, a

    def concat():                      # concat → star star*
        s, a = star()
        while peek() not in ("", "|", ")"):
            s2, a2 = star()
            edges.append((a, "", s2))
            a = a2
        return s, a

    def star():                        # star → atom '*'*
        nonlocal pos
        s, a = atom()
        while peek() == "*":
            pos += 1
            s, a = new_pair((count, s), (count, count + 1), (a, s), (a, count + 1))
        return s, a

    def atom():                        # atom → 문자 | '(' union ')'
        nonlocal pos
        c, pos = peek(), pos + 1
        if c != "(":
            s, a = new_pair()
            edges.append((s, c, a))
            return s, a
        s, a = union()
        assert peek() == ")", "닫는 괄호가 없다"
        pos += 1
        return s, a

    start, accept = union()
    assert pos == len(text), "식을 끝까지 읽지 못했다"
    return edges, start, accept, count


def to_dfa(edges, start):
    def close(S):                      # ε-폐포
        while True:
            more = {r for p, c, r in edges if p in S and c == ""} - S
            if not more:
                return frozenset(S)
            S = S | more
    order, table = [close({start})], {}
    for S in order:                    # order 가 늘어나는 동안 계속 돈다
        for c in SIGMA:
            T = table[(S, c)] = close({r for p, x, r in edges if p in S and x == c})
            if T not in order:
                order.append(T)
    return table, order


def matches(table, q, accept, w):
    for c in w:
        q = table[(q, c)]
    return accept in q


words = ["".join(p) for k in range(8) for p in product(SIGMA, repeat=k)]
print("정규식            NFA상태  ε간선  DFA상태  수락(길이≤7)")
rows = {}
for text in REGEXES:
    edges, start, accept, count = thompson(text)
    table, order = to_dfa(edges, start)
    accepted = [w for w in words if matches(table, order[0], accept, w)]
    assert accepted == [w for w in words if re.fullmatch(text, w)]      # 표준 라이브러리와 대조
    rows[text] = (count, len(order), accepted)
    print(f"{text:<16} {count:>7} {sum(e[1] == '' for e in edges):>6} {len(order):>8} {len(accepted):>10}")
assert rows["(1|01*0)*"][2] == [w for w in words if w.count("0") % 2 == 0]   # 상태 제거로 얻은 식
assert rows["(0|1)*1(0|1)"][:2] == (16, 5)
print(f"PASS 정규식 {len(REGEXES)}개가 문자열 {len(words)}개에서 re.fullmatch 와 일치")
