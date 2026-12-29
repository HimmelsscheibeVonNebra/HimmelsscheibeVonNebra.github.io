# 7주차: 문맥 자유 문법의 최좌단 유도를 모두 열거해 모호성을 확인한다.
from itertools import product

# 문법 = {비단말: [우변 문자열, ...]}.  대문자는 비단말, 나머지는 단말. ε-규칙은 쓰지 않는다.
G1 = {"E": ["E+E", "E*E", "a"]}                                  # 모호한 문법
G2 = {"E": ["E+T", "T"], "T": ["T*F", "F"], "F": ["a"]}          # 우선순위·결합 방향을 넣은 문법
TARGETS = ["a+a*a", "a+a+a", "a+a*a+a"]
MAX_LEN = 5


def leftmost_derivations(grammar, target, form="E"):
    """form 에서 target 까지 가는 최좌단 유도를 모두 돌려준다 (각 유도는 문장 형식의 리스트)."""
    i = next((k for k, c in enumerate(form) if c in grammar), None)
    if i is None:                                    # 비단말이 없다: 문장이 완성됐다
        return [[form]] if form == target else []
    if len(form) > len(target) or form[:i] != target[:i]:
        return []                                    # 길이는 줄지 않고, 단말 접두사는 바뀌지 않는다
    found = []
    for rhs in grammar[form[i]]:
        for rest in leftmost_derivations(grammar, target, form[:i] + rhs + form[i + 1:]):
            found.append([form] + rest)
    return found


def language(grammar, max_len):
    """길이 max_len 이하의 문장을 너비 우선으로 모두 만든다."""
    seen, frontier, sentences = {"E"}, ["E"], set()
    while frontier:
        nxt = []
        for form in frontier:
            i = next((k for k, c in enumerate(form) if c in grammar), None)
            if i is None:
                sentences.add(form)
                continue
            for rhs in grammar[form[i]]:
                new = form[:i] + rhs + form[i + 1:]
                if len(new) <= max_len and new not in seen:
                    seen.add(new)
                    nxt.append(new)
        frontier = nxt
    return sentences


print("문자열        G1 유도 수  G2 유도 수")
counts = {}
for t in TARGETS:
    counts[t] = (len(leftmost_derivations(G1, t)), len(leftmost_derivations(G2, t)))
    print(f"{t:<12} {counts[t][0]:>8} {counts[t][1]:>10}")
for k, d in enumerate(leftmost_derivations(G1, "a+a*a"), 1):
    print(f"G1 유도 {k}:", " ⇒ ".join(d))
print("G2 유도  :", " ⇒ ".join(leftmost_derivations(G2, "a+a*a")[0]))

L1, L2 = language(G1, MAX_LEN), language(G2, MAX_LEN)
print(f"길이 {MAX_LEN} 이하 문장:", sorted(L1, key=lambda w: (len(w), w)))
assert L1 == L2 and len(L1) == 7                 # 두 문법은 (이 범위에서) 같은 언어를 만든다
valid = {"".join(p) for k in range(MAX_LEN + 1) for p in product("a+*", repeat=k)
         if k % 2 == 1 and all((c == "a") == (i % 2 == 0) for i, c in enumerate(p))}
assert L1 == valid                               # a 와 연산자가 번갈아 나오는 문자열
assert counts == {"a+a*a": (2, 1), "a+a+a": (2, 1), "a+a*a+a": (5, 1)}
print(f"PASS G1 은 a+a*a 에 최좌단 유도 2개(모호), G2 는 1개, 길이 {MAX_LEN} 이하 문장 {len(L1)}개 일치")
