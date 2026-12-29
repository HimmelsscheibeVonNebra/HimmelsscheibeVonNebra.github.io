# 11주차 · 바인더 구현: 이름 검사와 반환 검사가 내는 진단 (첫 오류에서 멈춘다)
N, V = (lambda v: ("num", v)), (lambda name: ("var", name))
MUL = lambda a, b: ("binary", "*", a, b)
PRICE = ("price", ["age", "seats"], [("decl", "unit", N(5)),
         ("if", ("binary", "<", V("age"), N(13)), ("assign", "unit", N(3))),
         ("return", MUL(V("unit"), V("seats")))])
main = lambda *body: ("main", [], list(body))
CASES = {                                                   # 이름: (함수 목록, 기대 결과)
    "ticket": ([PRICE, main(("return", ("call", "price", N(12), N(4))))], "ok"),
    "자기 초기화": ([main(("decl", "x", V("x")), ("return", V("x")))], "self initialization of x"),
    "같은 범위 재선언": ([main(("decl", "a", N(1)), ("decl", "a", N(2)), ("return", V("a")))], "duplicate local a"),
    "선언 없는 쓰기": ([main(("assign", "y", N(3)), ("return", N(0)))], "unknown local y"),
    "인자 누락": ([PRICE, main(("return", ("call", "price", N(12))))], "wrong arity for price"),
    "뒤에 정의된 함수": ([main(("return", ("call", "price", N(12), N(4)))), PRICE], "function not yet defined: price"),
    "else 없는 반환": ([main(("if", N(1), ("return", N(1))))], "function may fall through"),
    "양쪽 반환": ([main(("if", N(1), ("return", N(1)), ("return", N(2))))], "ok"),
}

class BindError(Exception): pass
def returns(n):                                             # 구조만 보고 판단한다: 조건의 값은 보지 않는다
    if n[0] == "return": return True
    if n[0] == "block": return any(returns(k) for k in n[1:])
    if n[0] == "if" and len(n) == 4: return returns(n[2]) and returns(n[3])
    return False

def bind(functions):
    sigs = {name: len(params) for name, params, _ in functions}       # 모든 함수의 인자 수
    visible = set()                                                   # 지금까지 정의가 나온 함수
    lookup = lambda name: next((s[name] for s in reversed(scopes) if name in s), None)
    def visit(n):
        nonlocal count, initializing
        tag = n[0]
        if tag == "block":
            scopes.append({})
            for k in n[1:]: visit(k)
            scopes.pop()
        elif tag == "decl":
            if n[1] in scopes[-1]: raise BindError(f"duplicate local {n[1]}")   # 현재 사전만 본다
            scopes[-1][n[1]], count = count, count + 1
            initializing = scopes[-1][n[1]]
            visit(n[2])
            initializing = None
        elif tag in ("var", "assign"):
            slot = lookup(n[1])
            if slot is None: raise BindError(f"unknown local {n[1]}")
            if slot == initializing: raise BindError(f"self initialization of {n[1]}")
            for k in n[2:]: visit(k)
        elif tag == "call":
            if n[1] not in sigs: raise BindError(f"unknown function {n[1]}")
            if n[1] not in visible: raise BindError(f"function not yet defined: {n[1]}")
            if len(n) - 2 != sigs[n[1]]: raise BindError(f"wrong arity for {n[1]}")
            for k in n[2:]: visit(k)
        else:                                                         # num, binary, if, return
            for k in n[1:]:
                if isinstance(k, tuple): visit(k)
    for name, params, body in functions:
        visible.add(name)                                             # 자기 자신은 부를 수 있다
        scopes, count, initializing = [{p: i for i, p in enumerate(params)}], len(params), None
        for statement in body: visit(statement)
        if not returns(("block", *body)): raise BindError("function may fall through")
    return "ok"

for name, (functions, expected) in CASES.items():
    try:
        got = bind(functions)
    except BindError as e:
        got = str(e)
    print(f"{name:<12} {'통과' if got == 'ok' else 'bind 오류: ' + got}")
    assert got == expected, (name, got)
print("PASS 정상 2건 통과, 오류 6건은 자기 초기화·재선언·미선언·인자 수·정의 순서·반환 누락으로 거절")
