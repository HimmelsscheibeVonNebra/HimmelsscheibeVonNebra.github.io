# 12주차 · 값 스택 IR 구현: 식 트리를 후위 순서로 내리고 (소비, 생산) 으로 깊이를 검산한다
N = lambda v: ("num", v)
B = lambda op, a, b: ("binary", op, a, b)
BIN = {"+": "add", "-": "sub", "*": "mul"}
FUNCS = {"f": lambda a, b: a * b, "seven": lambda: 7}      # 호출 대상의 동작(이 주에는 주어진 것으로 본다)
EXPRS = {
    "(6 - 2) * (1 + 3)": B("*", B("-", N(6), N(2)), B("+", N(1), N(3))),
    "2 * (3 + 5)": B("*", N(2), B("+", N(3), N(5))),
    "((1 + 2) + 3) + 4": B("+", B("+", B("+", N(1), N(2)), N(3)), N(4)),
    "1 + (2 + (3 + 4))": B("+", N(1), B("+", N(2), B("+", N(3), N(4)))),
    "f(2, 3 + 4)": ("call", "f", N(2), B("+", N(3), N(4))),
    "1 + seven()": B("+", N(1), ("call", "seven")),
    "-(+5)": ("unary", "-", ("unary", "+", N(5))),
}

def lower(n, code):
    if n[0] == "num":
        code.append(("const", n[1]))
    elif n[0] == "binary":
        lower(n[2], code)                    # 왼쪽 먼저: 그 값이 스택 아래에 남아 기다린다
        lower(n[3], code)
        code.append((BIN[n[1]],))
    elif n[0] == "unary":
        lower(n[2], code)
        if n[1] == "-": code.append(("neg",))    # 단항 + 는 명령을 만들지 않는다
    elif n[0] == "call":
        for arg in n[2:]: lower(arg, code)       # 인자도 식이다: 왼쪽부터
        code.append(("call", n[1], len(n) - 2))
    return code

def effect(ins):                             # 순변화가 아니라 (꺼내는 수, 올리는 수)
    op = ins[0]
    if op == "const": return 0, 1
    if op in BIN.values(): return 2, 1
    if op == "neg": return 1, 1
    if op == "call": return ins[2], 1
    if op == "ret": return 1, 0
    raise ValueError(op)

def run(code):
    stack, depths = [], []
    for ins in code:
        take, give = effect(ins)
        assert len(stack) >= take, "IR stack underflow"
        depths.append(len(stack))            # 실행 전 깊이
        args = [stack.pop() for _ in range(take)][::-1]
        if ins[0] == "const": stack.append(ins[1])
        elif ins[0] == "add": stack.append(args[0] + args[1])
        elif ins[0] == "sub": stack.append(args[0] - args[1])
        elif ins[0] == "mul": stack.append(args[0] * args[1])
        elif ins[0] == "neg": stack.append(-args[0])
        elif ins[0] == "call": stack.append(FUNCS[ins[1]](*args))
        else: result = args[0]
    assert not stack, "unbalanced return"
    return depths, max(depths), result

table = {}
for text, tree in EXPRS.items():
    code = lower(tree, []) + [("ret",)]
    depths, peak, result = run(code)
    table[text] = (len(code), peak, result)
    print(f"{text:<18} {'; '.join(' '.join(map(str, i)) for i in code)}")
    print(f"{'':<18} d={depths} peak={peak} 값={result}")
assert table["(6 - 2) * (1 + 3)"] == (8, 3, 16) and table["2 * (3 + 5)"] == (6, 3, 16)
assert table["((1 + 2) + 3) + 4"] == (8, 2, 10) and table["1 + (2 + (3 + 4))"] == (8, 4, 10)
assert table["f(2, 3 + 4)"] == (6, 3, 14) and table["1 + seven()"] == (4, 2, 8) and table["-(+5)"] == (3, 1, -5)
print("PASS (6-2)*(1+3) 은 명령 8개·peak 3·값 16, 같은 합 10 도 묶는 방향에 따라 peak 2 와 4")
