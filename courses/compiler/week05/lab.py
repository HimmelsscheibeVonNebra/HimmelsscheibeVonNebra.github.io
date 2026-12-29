# 5주차 · 바인더: 같은 철자의 x 가 언제 다른 저장 칸(슬롯)을 뜻하는가
N, V, ADD = (lambda v: ("num", v)), (lambda name: ("var", name)), (lambda a, b: ("add", a, b))

# A: int x = 1; { int x = 2; x = x + 1; } return x;
PROGRAM_A = ("block", ("decl", "x", N(1)),
             ("block", ("decl", "x", N(2)), ("assign", "x", ADD(V("x"), N(1)))),
             ("return", V("x")))
# B: 안쪽 선언에서 int 하나를 지운 것 -> int x = 1; { x = 2; x = x + 1; } return x;
PROGRAM_B = ("block", ("decl", "x", N(1)),
             ("block", ("assign", "x", N(2)), ("assign", "x", ADD(V("x"), N(1)))),
             ("return", V("x")))
# C: examples/bad_scope.c -> { int inside = 4; } return inside;
PROGRAM_C = ("block", ("block", ("decl", "inside", N(4))), ("return", V("inside")))

class BindError(Exception): pass

def bind(node, scopes, state):
    tag = node[0]                               # 이름을 슬롯 번호로 바꾼 새 트리를 돌려준다
    if tag == "num":
        return node
    if tag == "block":
        scopes.append({})                       # 블록에 들어가면 사전을 하나 더 쌓는다
        kids = [bind(k, scopes, state) for k in node[1:]]
        scopes.pop()                            # 나오면 이름은 사라지지만 번호는 되돌리지 않는다
        return ("block", *kids)
    if tag in ("decl", "var", "assign"):
        name = node[1]
        if tag == "decl":
            if name in scopes[-1]:
                raise BindError(f"duplicate local {name}")
            scopes[-1][name] = state["count"]   # 새 칸: 함수 안에서 0, 1, 2, ...
            state["count"] += 1
        slot = next((s[name] for s in reversed(scopes) if name in s), None)   # 가장 안쪽부터 찾는다
        if slot is None:
            raise BindError(f"unknown local {name}")
        state["log"].append(f"{ {'decl': '선언', 'var': '읽기', 'assign': '쓰기'}[tag]} {name} -> s{slot}")
        return (tag, slot, *(bind(k, scopes, state) for k in node[2:]))
    return (tag, *(bind(k, scopes, state) for k in node[1:]))

def run(node, cells):
    tag = node[0]
    if tag == "num":
        return node[1]
    if tag == "var":
        return cells[node[1]]
    if tag == "add":
        return run(node[1], cells) + run(node[2], cells)
    if tag in ("decl", "assign"):
        cells[node[1]] = run(node[2], cells)
    elif tag == "block":
        return next((r for r in (run(k, cells) for k in node[1:]) if r is not None), None)
    return run(node[1], cells) if tag == "return" else None

results = {}
for label, program in (("A", PROGRAM_A), ("B", PROGRAM_B), ("C", PROGRAM_C)):
    state = {"count": 0, "log": []}
    try:
        bound = bind(program, [], state)
        cells = [None] * state["count"]
        results[label] = (state["count"], run(bound, cells), cells)
        print(f"[{label}] slots={state['count']}  " + " | ".join(state["log"]))
        print(f"     반환값 {results[label][1]}, 끝났을 때의 칸 {cells}")
    except BindError as e:
        results[label] = f"bind: {e}"
        print(f"[{label}] {results[label]}  (그때까지: {' | '.join(state['log'])})")

assert results["A"] == (2, 1, [1, 3])      # 안쪽 x 는 s1, 바깥 x 는 s0 그대로
assert results["B"] == (1, 3, [3])         # int 를 지우면 같은 칸 s0 에 쓴다
assert results["C"] == "bind: unknown local inside"
print("PASS A 는 슬롯 2개에 반환 1, B 는 슬롯 1개에 반환 3, bad_scope 는 bind 단계에서 거절")
