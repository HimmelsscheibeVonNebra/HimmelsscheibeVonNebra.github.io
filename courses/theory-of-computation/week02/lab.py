# 2주차: DFA 시뮬레이터. 이진수가 3의 배수인지 판정하고, 곱 구성으로 6의 배수를 만든다.
from itertools import product

SIGMA = "01"
# DFA = (상태 집합, 전이 함수 dict, 시작 상태, 수락 상태 집합)
M3 = ({0, 1, 2}, {(r, b): (2 * r + int(b)) % 3 for r in range(3) for b in SIGMA}, 0, {0})
EVEN = ({"e", "o"}, {(q, b): "e" if b == "0" else "o" for q in "eo" for b in SIGMA}, "e", {"e"})
TRACE_INPUTS = ["110", "1101"]


def run(dfa, w):
    """확장 전이 함수: 지나간 상태열을 돌려준다."""
    _, delta, q, _ = dfa
    path = [q]
    for c in w:
        q = delta[(q, c)]
        path.append(q)
    return path


def accepts(dfa, w):
    return run(dfa, w)[-1] in dfa[3]


def product_dfa(d1, d2, both=True):
    """곱 구성. both=True 면 교집합, False 면 합집합. 도달 가능한 상태만 만든다."""
    start = (d1[2], d2[2])
    states, todo, delta = {start}, [start], {}
    while todo:
        p, q = todo.pop()
        for c in SIGMA:
            nxt = (d1[1][(p, c)], d2[1][(q, c)])
            delta[((p, q), c)] = nxt
            if nxt not in states:
                states.add(nxt)
                todo.append(nxt)
    final = {(p, q) for p, q in states if ((p in d1[3]) and (q in d2[3]) if both else (p in d1[3]) or (q in d2[3]))}
    return states, delta, start, final


def complement(dfa):
    return dfa[0], dfa[1], dfa[2], dfa[0] - dfa[3]


print("M3 전이표 (상태 = 지금까지 읽은 수를 3으로 나눈 나머지)")
for r in range(3):
    print(f"  상태 {r}: 0 → {M3[1][(r, '0')]}, 1 → {M3[1][(r, '1')]}")
for w in TRACE_INPUTS:
    path = run(M3, w)
    print(f"입력 {w} (십진 {int(w, 2)}): 상태열 {' → '.join(map(str, path))} → {'수락' if accepts(M3, w) else '거부'}")
assert run(M3, "1101") == [0, 1, 0, 0, 1] and accepts(M3, "110")

M6 = product_dfa(M3, EVEN)
NOT3 = complement(M3)
print("곱 DFA 상태 수:", len(M6[0]), "수락 상태:", sorted(M6[3]))
words = ["".join(p) for k in range(9) for p in product(SIGMA, repeat=k)]
value = lambda w: int(w, 2) if w else 0          # ε 은 0 으로 본다
assert all(accepts(M3, w) == (value(w) % 3 == 0) for w in words)
assert all(accepts(M6, w) == (value(w) % 6 == 0) for w in words)
assert all(accepts(NOT3, w) != accepts(M3, w) for w in words)
accepted = [w for w in words if accepts(M6, w) and len(w) == 4]
print("길이 4 인 6의 배수:", accepted)
print(f"PASS 문자열 {len(words)}개에서 M3·곱 DFA(상태 {len(M6[0])}개)·여집합 DFA 검산")
