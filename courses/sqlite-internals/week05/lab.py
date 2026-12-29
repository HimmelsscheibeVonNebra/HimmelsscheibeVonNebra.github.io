# 5주차 실습: 재귀 하강 파서로 SELECT 한 문장을 트리로 만든다
# (SQLite 의 파서는 Lemon 이 parse.y 에서 만든 LALR(1) 표 구동 파서다. 여기서는 같은 문법 일부를
#  손으로 쓴 재귀 하강으로 흉내 낸다. 우선순위: OR < AND < 비교 < 덧셈·뺄셈 < 항)
import re

SQL = "SELECT a, b FROM t WHERE a = 2 OR b = 'x' AND a + 1 > 3"
TOKEN_RE = re.compile(r"\s*(?:(\d+)|('(?:[^']|'')*')|([A-Za-z_]\w*)|(<=|>=|<>|!=|==|[=<>+\-*,();]))")
KEYWORDS = {"SELECT", "FROM", "WHERE", "AND", "OR"}


def tokenize(sql):
    out, pos = [], 0
    while pos < len(sql.rstrip()):
        m = TOKEN_RE.match(sql, pos)
        if not m:
            raise SyntaxError(f"unrecognized token: {sql[pos:].strip()[:1]!r}")
        num, string, word, op = m.groups()
        if num:
            out.append(("INTEGER", int(num)))
        elif string:
            out.append(("STRING", string[1:-1].replace("''", "'")))
        elif word:
            out.append((word.upper(), word) if word.upper() in KEYWORDS else ("ID", word))
        else:
            out.append((op, op))
        pos = m.end()
    return out + [("EOF", "")]


class Parser:
    def __init__(self, sql):
        self.toks, self.i = tokenize(sql), 0

    def peek(self):
        return self.toks[self.i][0]

    def take(self, kind):
        tk, text = self.toks[self.i]
        if tk != kind:
            raise SyntaxError(f'near "{text}": syntax error')
        self.i += 1
        return text

    def select(self):
        self.take("SELECT")
        cols = [self.expr()]
        while self.peek() == ",":
            self.take(",")
            cols.append(self.expr())
        self.take("FROM")
        node = {"op": "SELECT", "pEList": cols, "pSrc": self.take("ID"), "pWhere": None}
        if self.peek() == "WHERE":
            self.take("WHERE")
            node["pWhere"] = self.expr()
        if self.peek() == ";":
            self.take(";")
        self.take("EOF")
        return node

    def binary(self, ops, lower):
        left = lower()
        while self.peek() in ops:
            op = self.take(self.peek())
            left = (ops[op], left, lower())          # 왼쪽 결합
        return left

    def expr(self):
        return self.binary({"OR": "OR"}, self.and_expr)

    def and_expr(self):
        return self.binary({"AND": "AND"}, self.compare)

    def compare(self):
        return self.binary({"=": "EQ", "==": "EQ", "<>": "NE", "!=": "NE", "<": "LT", "<=": "LE", ">": "GT", ">=": "GE"},
                           self.term)

    def term(self):
        return self.binary({"+": "PLUS", "-": "MINUS"}, self.primary)

    def primary(self):
        tk = self.peek()
        if tk in ("INTEGER", "STRING", "ID"):
            return (tk, self.take(tk))
        self.take("(")
        inner = self.expr()
        self.take(")")
        return inner


def show(node, depth=0):
    pad = "  " * depth
    if node[0] in ("INTEGER", "STRING", "ID"):
        print(f"{pad}{node[0]} {node[1]!r}")
    else:
        print(f"{pad}{node[0]}")
        show(node[1], depth + 1)
        show(node[2], depth + 1)


def count(node):
    return 1 if node[0] in ("INTEGER", "STRING", "ID") else 1 + count(node[1]) + count(node[2])


tree = Parser(SQL).select()
print("pEList:", tree["pEList"], " pSrc:", tree["pSrc"])
print("pWhere:")
show(tree["pWhere"])

simple = Parser("SELECT b FROM t WHERE a = 2;").select()
assert simple == {"op": "SELECT", "pEList": [("ID", "b")], "pSrc": "t", "pWhere": ("EQ", ("ID", "a"), ("INTEGER", 2))}
w = tree["pWhere"]
assert w[0] == "OR" and w[2][0] == "AND" and w[2][2] == ("GT", ("PLUS", ("ID", "a"), ("INTEGER", 1)), ("INTEGER", 3))
assert count(w) == 13
assert Parser("SELECT a FROM t WHERE (a = 2 OR b = 'x') AND a > 3").select()["pWhere"][0] == "AND"
assert Parser("SELECT nosuch FROM t").select()["pEList"] == [("ID", "nosuch")]   # 파서는 이름의 뜻을 모른다
try:
    Parser("SELECT b t WHERE a = 2").select()
    raise AssertionError("문법 오류가 나와야 한다")
except SyntaxError as e:
    print("오류 예:", e)
    assert str(e) == 'near "t": syntax error'
print(f"PASS WHERE 트리 노드 {count(w)}개, 루트는 {w[0]} (AND 가 OR 보다 먼저 묶인다)")
