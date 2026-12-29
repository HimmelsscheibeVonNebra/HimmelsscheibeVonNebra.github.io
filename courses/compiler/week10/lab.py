# 10주차 · 파서 구현: 우선순위 문턱(floor)으로 식을 묶고, 자기 것이 아닌 토큰은 호출자에게 남긴다
import re
PRECEDENCE = {"==": 1, "!=": 1, "<": 2, "<=": 2, ">": 2, ">=": 2, "+": 3, "-": 3, "*": 4, "/": 4, "%": 4}
VALUES = {"a": 20, "b": 8, "c": 3}

class Parser:
    def __init__(self, text, bump=1):
        self.tokens = re.findall(r"[A-Za-z_]\w*|\d+|==|!=|<=|>=|[-+*/%<>!(),;]", text) + ["eof"]
        self.i, self.bump, self.log = 0, bump, []
    def peek(self):
        return self.tokens[self.i]
    def take(self, expected=None):
        assert expected in (None, self.peek()), f"expected {expected}, got {self.peek()}"
        self.i += 1
        return self.tokens[self.i - 1]
    def expr(self, floor=1):
        left = self.prefix()
        while PRECEDENCE.get(self.peek(), 0) >= floor:      # 문턱보다 약한 연산자는 건드리지 않는다
            op = self.take()
            self.log.append(f"문턱 {floor}: {op} 소비 -> 오른쪽은 문턱 {PRECEDENCE[op] + self.bump}")
            right = self.expr(PRECEDENCE[op] + self.bump)   # 한 단계 높여야 동순위가 왼쪽으로 묶인다
            left = (op, left, right)
        return left
    def prefix(self):
        t = self.take()
        if t in ("+", "-", "!"):
            return (t, self.prefix())
        if t == "(":
            inner = self.expr()
            self.take(")")
            return inner
        if t.isdigit():
            return int(t)
        if self.peek() != "(":
            return t                                        # 변수
        self.take("(")
        args = [] if self.peek() == ")" else [self.expr()]
        while self.peek() == ",":                           # 쉼표는 식이 남긴 것을 호출 규칙이 소비한다
            args.append(self.take() and self.expr())
        self.take(")")
        return ("call", t, *args)

def show(n):
    if not isinstance(n, tuple): return str(n)
    if n[0] == "call": return f"{n[1]}({', '.join(show(k) for k in n[2:])})"
    return f"({n[0]}{show(n[1])})" if len(n) == 2 else f"({show(n[1])} {n[0]} {show(n[2])})"

def value(n):
    if not isinstance(n, tuple): return VALUES[n] if isinstance(n, str) else n
    if len(n) == 2: return -value(n[1]) if n[0] == "-" else value(n[1])
    a, b = value(n[1]), value(n[2])
    return {"+": a + b, "-": a - b, "*": a * b, "/": a // b}[n[0]]     # 예제는 양수 나눗셈만 쓴다

right_way, wrong_way = Parser("a - b - c"), Parser("a - b - c", bump=0)
for name, p in (("rank+1", right_way), ("rank  ", wrong_way)):
    tree = p.expr()
    print(f"[{name}] {show(tree)} = {value(tree)}")
    for line in p.log: print("    " + line)
assert show(Parser("a - b - c").expr()) == "((a - b) - c)" and value(Parser("a - b - c").expr()) == 9
assert show(Parser("a - b - c", 0).expr()) == "(a - (b - c))" and value(Parser("a - b - c", 0).expr()) == 15

p = Parser("16 / (2 + 2) - 1 ; x")
tree = p.expr()
print(f"{show(tree)} = {value(tree)}, 남긴 토큰 {p.peek()!r}")
assert tree == ("-", ("/", 16, ("+", 2, 2)), 1) and value(tree) == 3 and p.peek() == ";"
call = Parser("f(1, 2 + 3 * 4)").expr()
print(f"{show(call)}: 인자 {len(call) - 2}개")
assert call == ("call", "f", 1, ("+", 2, ("*", 3, 4)))
print("PASS rank+1 이면 (a-b)-c=9, rank 그대로면 a-(b-c)=15, 16/(2+2)-1=3 뒤에 ; 를 남긴다")
