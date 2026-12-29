# 9주차: 비결정적 푸시다운 오토마타(PDA) 시뮬레이터와 CFG → PDA 구성.
from itertools import product

# 전이 = {(상태, 입력 기호 또는 "", 꺼낼 스택 기호 또는 ""): [(다음 상태, 넣을 문자열), ...]}
# 스택은 문자열이고 맨 앞 글자가 꼭대기다. 입력을 다 읽고 수락 상태에 있으면 수락한다.
PAL = {("s", "", ""): [("push", "$")], ("push", "", ""): [("pop", "")], ("pop", "", "$"): [("acc", "")]}
for c in "ab":
    PAL[("push", c, "")] = [("push", c)]          # 앞 절반: 읽은 기호를 쌓는다
    PAL[("pop", c, c)] = [("pop", "")]            # 뒤 절반: 꼭대기와 같으면 꺼낸다
GRAMMAR = {"S": ["aSbS", ""]}                     # 균형 잡힌 괄호 (a = 여는 괄호, b = 닫는 괄호)


def cfg_to_pda(grammar, start="S"):
    """하향식 구성: 스택에서 비단말은 규칙의 우변으로 바꾸고, 단말은 입력과 맞춰 꺼낸다."""
    delta = {("s", "", ""): [("loop", start + "$")], ("loop", "", "$"): [("acc", "")]}
    for head, bodies in grammar.items():
        delta[("loop", "", head)] = [("loop", body) for body in bodies]
    for c in {c for bodies in grammar.values() for body in bodies for c in body if c not in grammar}:
        delta[("loop", c, c)] = [("loop", "")]
    return delta


def run(delta, w, start="s", final="acc"):
    """가능한 모든 형상 (상태, 읽은 위치, 스택) 을 너비 우선으로 탐색한다."""
    seen, frontier, levels = {(start, 0, "")}, [(start, 0, "")], []
    while frontier:
        levels.append(frontier)
        nxt = []
        for q, i, stack in frontier:
            if q == final and i == len(w):
                return True, len(seen), levels
            for (p, a, pop), moves in delta.items():
                if p == q and w[i:i + len(a)] == a and stack.startswith(pop):
                    for r, push in moves:
                        config = (r, i + len(a), push + stack[len(pop):])
                        if config not in seen:
                            seen.add(config)
                            nxt.append(config)
        frontier = nxt
    return False, len(seen), levels


def balanced(w):
    depth = 0
    for c in w:
        depth += 1 if c == "a" else -1
        if depth < 0:
            return False
    return depth == 0


ok, explored, levels = run(PAL, "abba")
print("PAL 이 abba 를 읽을 때 단계별 형상 (상태, 읽은 글자 수, 스택):")
for step, level in enumerate(levels):
    print(f"  {step}단계:", ", ".join(f"({q},{i},{s or 'ε'})" for q, i, s in level))
assert ok and not run(PAL, "abab")[0]
BAL = cfg_to_pda(GRAMMAR)
print("CFG → PDA 전이 수:", sum(len(m) for m in BAL.values()), "/ aabb 탐색 형상 수:", run(BAL, "aabb")[1])
words = ["".join(p) for k in range(9) for p in product("ab", repeat=k)]
assert all(run(PAL, w)[0] == (len(w) % 2 == 0 and w == w[::-1]) for w in words)
assert all(run(BAL, w)[0] == balanced(w) for w in words)
count = sum(run(BAL, w)[0] for w in words)
print("길이 8 이하에서 수락한 균형 문자열 수:", count)
assert count == 1 + 1 + 2 + 5 + 14
print(f"PASS 짝수 길이 회문 PDA 와 CFG 에서 만든 PDA 를 문자열 {len(words)}개로 검산 (abba 탐색 형상 {explored}개)")
