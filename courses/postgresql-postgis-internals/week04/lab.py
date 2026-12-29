# 4주차: 어휘 분석 → 재귀 하강 파서(원시 파스 트리) → 분석(이름을 Var 로 바꾼 쿼리 트리)
import re

CATALOG = {"parcels": [("id", "int4"), ("name", "text"), ("area", "int4")]}
SQL = "SELECT name, area + 10 FROM parcels WHERE area < 500"
KEYWORDS = {"SELECT", "FROM", "WHERE"}

def lex(sql):                                   # scan.l 의 역할: 문자열 → (종류, 값) 토큰
    kind = lambda w: ("KEYWORD" if w in KEYWORDS else "ICONST" if w.isdigit()
                      else "IDENT" if w[0].isalpha() else "OP")
    return [(kind(w), w) for w in re.findall(r"[A-Za-z_]\w*|\d+|[+<>=,]", sql)] + [("EOF", "")]

class Parser:                                   # gram.y 의 역할: 문법 규칙으로 트리를 만든다
    def __init__(self, tokens):
        self.t, self.i = tokens, 0
    def peek(self):
        return self.t[self.i][1]
    def take(self, value=None):
        kind, v = self.t[self.i]
        assert value is None or v == value, f'syntax error at or near "{v}"'
        self.i += 1
        return kind, v
    def primary(self):
        kind, v = self.take()
        return ("A_Const", int(v)) if kind == "ICONST" else ("ColumnRef", v)
    def expr(self, ops=("<>=", "+")):           # 뒤쪽 연산자일수록 먼저 묶인다: '+' 가 '<' 보다 우선
        if not ops:
            return self.primary()
        left = self.expr(ops[1:])
        while self.peek() and self.peek() in ops[0]:
            left = ("A_Expr", self.take()[1], left, self.expr(ops[1:]))
        return left
    def select(self):
        self.take("SELECT")
        targets = [self.expr()]
        while self.peek() == ",":
            self.take()
            targets.append(self.expr())
        self.take("FROM")
        rel = self.take()[1]
        self.take("WHERE")
        return {"targetList": targets, "fromClause": rel, "whereClause": self.expr()}

def transform(node, cols):                      # analyze.c · parse_expr.c 의 역할, 마지막 원소가 타입
    if node[0] == "A_Const":
        return ("Const", node[1], "int4")
    if node[0] == "ColumnRef":
        names = [c for c, _ in cols]
        assert node[1] in names, f'column "{node[1]}" does not exist'
        return ("Var", 1, names.index(node[1]) + 1, cols[names.index(node[1])][1])
    left, right = transform(node[2], cols), transform(node[3], cols)
    assert left[-1] == right[-1] == "int4", f"operator does not exist: {left[-1]} {node[1]} {right[-1]}"
    return ("OpExpr", node[1], left, right, "bool" if node[1] in "<>=" else "int4")

tokens = lex(SQL)
raw = Parser(tokens).select()
cols = CATALOG[raw["fromClause"]]
query = {"targetList": [transform(t, cols) for t in raw["targetList"]], "qual": transform(raw["whereClause"], cols)}
print("토큰", len(tokens) - 1, "개:", " ".join(v for _, v in tokens[:-1]))
for key in ("targetList", "whereClause"):
    print(f"원시 트리 {key:11s}:", raw[key])
for key in ("targetList", "qual"):
    print(f"쿼리 트리 {key:11s}:", query[key])
assert len(tokens) - 1 == 12
assert raw["targetList"][1] == ("A_Expr", "+", ("ColumnRef", "area"), ("A_Const", 10))
assert query["targetList"][0] == ("Var", 1, 2, "text")
assert query["qual"] == ("OpExpr", "<", ("Var", 1, 3, "int4"), ("Const", 500, "int4"), "bool")
errors = []
for bad in (("ColumnRef", "owner"), ("A_Expr", "+", ("ColumnRef", "name"), ("A_Const", 1))):
    try:
        transform(bad, cols)
    except AssertionError as e:
        errors.append(str(e))
        print("분석 단계 오류:", e)
assert len(errors) == 2
print("PASS 토큰 12개, area → Var(varno=1, varattno=3), 없는 열과 text + int4 는 분석 단계에서 거부")
