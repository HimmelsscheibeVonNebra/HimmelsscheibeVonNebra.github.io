# 3주차: ε-전이가 있는 NFA 시뮬레이터와 부분집합 구성.
from itertools import product

SIGMA = "01"
# NFA = (전이 dict {(상태, 기호 또는 ""): 상태 집합}, 시작 상태, 수락 상태 집합).  "" 는 ε.
N1 = ({("a", "0"): {"a"}, ("a", "1"): {"a", "b"}, ("b", "0"): {"c"}, ("b", "1"): {"c"},
       ("c", "0"): {"d"}, ("c", "1"): {"d"}}, "a", {"d"})        # 뒤에서 세 번째 기호가 1
N2 = ({("p", "0"): {"p"}, ("p", ""): {"q"}, ("q", "1"): {"q"}}, "p", {"q"})   # 0*1*


def closure(nfa, states):
    """ε-폐포: ε 전이만으로 갈 수 있는 상태를 모두 더한다."""
    result, todo = set(states), list(states)
    while todo:
        for r in nfa[0].get((todo.pop(), ""), ()):
            if r not in result:
                result.add(r)
                todo.append(r)
    return frozenset(result)


def move(nfa, states, c):
    return closure(nfa, {r for q in states for r in nfa[0].get((q, c), ())})


def nfa_accepts(nfa, w):
    current = closure(nfa, {nfa[1]})
    for c in w:
        current = move(nfa, current, c)
    return bool(current & nfa[2])


def subset_construction(nfa):
    """도달 가능한 부분집합만 DFA 상태로 만든다."""
    start = closure(nfa, {nfa[1]})
    table, order = {}, [start]
    for S in order:                      # order 가 늘어나는 동안 계속 돈다
        for c in SIGMA:
            T = move(nfa, S, c)
            table[(S, c)] = T
            if T not in order:
                order.append(T)
    return table, start, {S for S in order if S & nfa[2]}, order


def dfa_accepts(dfa, w):
    q = dfa[1]
    for c in w:
        q = dfa[0][(q, c)]
    return q in dfa[2]


name = lambda S: "{" + ",".join(sorted(S)) + "}" if S else "∅"
words = ["".join(p) for k in range(9) for p in product(SIGMA, repeat=k)]
sizes = []
for label, nfa, spec in [("N1", N1, lambda w: len(w) >= 3 and w[-3] == "1"),
                         ("N2", N2, lambda w: "10" not in w)]:
    dfa = subset_construction(nfa)
    print(f"{label} 의 부분집합 구성 (DFA 상태 {len(dfa[3])}개)")
    for S in dfa[3]:
        mark = "*" if S in dfa[2] else " "
        print(f" {mark}{name(S):<10} 0 → {name(dfa[0][(S, '0')]):<10} 1 → {name(dfa[0][(S, '1')])}")
    assert all(nfa_accepts(nfa, w) == dfa_accepts(dfa, w) == spec(w) for w in words)
    sizes.append(len(dfa[3]))
steps = [closure(N1, {"a"})]
for c in "0110":
    steps.append(move(N1, steps[-1], c))
print("N1 이 0110 을 읽는 동안의 상태 집합:", " → ".join(map(name, steps)))
assert sizes == [8, 3] and steps[-1] == frozenset("acd")
print(f"PASS NFA 와 부분집합 DFA 가 문자열 {len(words)}개에서 일치 (DFA 상태 {sizes[0]}개, {sizes[1]}개)")
