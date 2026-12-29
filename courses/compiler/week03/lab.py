# 3주차 · 식 파서: 문법의 층마다 함수 하나, 결과는 완전 괄호식과 값
import re
LEVELS = [("==", "!="), ("<", "<=", ">", ">="), ("+", "-"), ("*", "/", "%")]   # 낮은 순위부터
EXPRS = ["20-8-3", "20-(8-3)", "8-3*2", "18/3*2", "1+2<4==1", "-2*3", "7%4-(-13/4)"]


def parse(text):
    toks = re.findall(r"\d+|==|!=|<=|>=|[-+*/%<>!()]", text) + ["eof"]
    pos = 0

    def take():
        nonlocal pos
        pos += 1
        return toks[pos - 1]

    def level(k):                        # eq -> rel -> sum -> prod -> prefix
        if k == len(LEVELS):
            return prefix()
        left = level(k + 1)
        while toks[pos] in LEVELS[k]:    # 같은 층의 연산자는 반복으로: 왼쪽 결합
            op = take()
            left = (op, left, level(k + 1))
        return left

    def prefix():
        if toks[pos] in ("+", "-", "!"):
            return (take(), prefix())    # 단항 연산은 곱셈보다 강하게 묶인다
        if toks[pos] == "(":
            take()
            inner = level(0)
            assert take() == ")", "닫는 괄호가 필요하다"
            return inner                 # 괄호는 트리에 남지 않는다
        return int(take())

    node = level(0)
    assert toks[pos] == "eof", f"남은 토큰 {toks[pos]}"
    return node


def show(n):
    if isinstance(n, int):
        return str(n)
    return f"({n[0]}{show(n[1])})" if len(n) == 2 else f"({show(n[1])}{n[0]}{show(n[2])})"


def value(n):
    if isinstance(n, int):
        return n
    if len(n) == 2:
        v = value(n[1])
        return {"+": v, "-": -v, "!": int(v == 0)}[n[0]]
    a, b, op = value(n[1]), value(n[2]), n[0]
    if op in ("/", "%"):                 # C 의 나눗셈: 0 쪽으로 버림, 나머지는 a-(a/b)*b
        q = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
        return q if op == "/" else a - q * b
    return {"+": a + b, "-": a - b, "*": a * b, "<": int(a < b), "<=": int(a <= b),
            ">": int(a > b), ">=": int(a >= b), "==": int(a == b), "!=": int(a != b)}[op]


table = {}
for text in EXPRS:
    node = parse(text)
    table[text] = (show(node), value(node))
    print(f"{text:<13} 루트 {node[0]:<2}  {show(node):<22} = {value(node)}")

assert table["20-8-3"] == ("((20-8)-3)", 9) and table["20-(8-3)"] == ("(20-(8-3))", 15)
assert table["8-3*2"] == ("(8-(3*2))", 2) and table["18/3*2"] == ("((18/3)*2)", 12)
assert table["1+2<4==1"] == ("(((1+2)<4)==1)", 1) and table["-2*3"][1] == -6
assert table["7%4-(-13/4)"][1] == 6
print("PASS 20-8-3=9, 20-(8-3)=15, 8-3*2=2, 18/3*2=12: 우선순위와 왼쪽 결합")
