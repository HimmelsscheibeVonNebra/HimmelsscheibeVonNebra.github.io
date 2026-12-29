# 4주차 · 문장 파서: else 와 세미콜론은 어느 문장의 것인가 (트리를 만들고 그대로 실행)
import re
X0 = 3                                  # 블록에 들어가기 전의 x (int x = 3; 이 앞에 있다고 본다)
PROGRAMS = {"A": "{ if (1) if (0) x = 1; else x = 2; }",
            "B": "{ if (1) { if (0) x = 1; } else x = 2; }",
            "C": "{ while (x < 10) x = x + 4; x = x + 1; }"}
OPS = {"<": lambda a, b: int(a < b), "+": lambda a, b: a + b, "-": lambda a, b: a - b}

def parse(text):
    toks = re.findall(r"[A-Za-z_]\w*|\d+|[{}();=<+\-]", text) + ["eof"]
    pos = 0
    def take(expected=None):
        nonlocal pos
        assert expected in (None, toks[pos]), f"{expected} 자리에 {toks[pos]}"
        pos += 1
        return toks[pos - 1]
    def expr():                         # 이 모형의 식: 항 하나, 또는 항 연산자 항
        atom = lambda: int(take()) if toks[pos].isdigit() else take()
        left = atom()
        return (take(), left, atom()) if toks[pos] in OPS else left
    def statement():
        t, items = take(), []
        if t == "{":                    # 블록: } 가 나올 때까지 문장을 모은다
            while toks[pos] != "}":
                items.append(statement())
            take("}")
            return ("block", *items)
        if t in ("if", "while"):        # 조건 뒤에서 문장을 정확히 하나만 받는다
            take("(")
            node = [t, expr(), take(")") and statement()]
            if t == "if" and toks[pos] == "else":   # 방금 본문을 끝낸, 가장 가까운 if 가 else 를 갖는다
                node.append(take() and statement())
            return tuple(node)
        node = ("assign " + t, take("=") and expr())
        take(";")                       # 세미콜론은 단순 문장(대입)이 요구한다
        return node
    return statement()

def show(n, level):
    is_stmt = isinstance(n, tuple) and n[0] not in OPS
    print("  " * level + (n[0] if is_stmt else f"식 {n}"))
    for kid in n[1:] if is_stmt else ():
        show(kid, level + 1)

def run(n, env):
    ev = lambda e: e if isinstance(e, int) else env[e] if isinstance(e, str) else OPS[e[0]](ev(e[1]), ev(e[2]))
    if n[0] == "block":
        for kid in n[1:]:
            run(kid, env)
    elif n[0] == "if":                  # 조건이 참이면 둘째 자식, 거짓이면 (있을 때만) 셋째 자식
        for kid in n[2:3] if ev(n[1]) else n[3:4]:
            run(kid, env)
    elif n[0] == "while":
        while ev(n[1]):
            run(n[2], env)
    else:
        env[n[0].split()[1]] = ev(n[1])
    return env["x"]

got = {}
for name, text in PROGRAMS.items():
    print(f"[{name}] {text}")
    show(parse(text), 1)
    got[name] = run(parse(text), {"x": X0})
    print(f"  -> 끝난 뒤 x = {got[name]}")
a_if, b_if = parse(PROGRAMS["A"])[1], parse(PROGRAMS["B"])[1]
assert len(a_if) - 1 == 2 and len(a_if[2]) - 1 == 3     # A: 바깥 if 자식 2개, 안쪽 if 자식 3개
assert len(b_if) - 1 == 3 and b_if[2][0] == "block"     # B: 중괄호가 else 를 바깥 if 로 보낸다
assert got == {"A": 2, "B": 3, "C": 12}
print("PASS else 는 가장 가까운 if 에(A: x=2, B: x=3 그대로), while 본문은 문장 하나(C: x=12)")
