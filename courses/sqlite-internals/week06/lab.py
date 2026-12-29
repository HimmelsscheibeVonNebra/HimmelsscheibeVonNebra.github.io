# 6주차 실습: 이름 해석과 코드 생성 모형
# 트리의 ID 를 (커서, 컬럼 번호)로 바꾸고(resolve.c), 전체 스캔 루프의 명령어를 발행한다(expr.c, select.c).
# 발행 결과를 SQLite 3.54.1 의 EXPLAIN 출력(sample.db)과 비교한다.
SCHEMA = {"u": {"root": 3, "cols": ["id", "name", "tid"], "ipk": "id"}}   # id 는 INTEGER PRIMARY KEY
SCHEMA_COOKIE = 3
QUERY = {"cols": ["id", "name"], "table": "u",
         "where": ("AND", ("EQ", ("ID", "tid"), ("INTEGER", 2)), ("NE", ("ID", "name"), ("STRING", "x")))}


def resolve(node, table):
    """ID 노드를 COLUMN(커서 0, 컬럼 번호)로 바꾼다. rowid 별칭은 -1."""
    if node[0] == "ID":
        t = SCHEMA[table]
        if node[1] not in t["cols"]:
            raise NameError(f"no such column: {node[1]}")
        return ("COLUMN", 0, -1 if node[1] == t["ipk"] else t["cols"].index(node[1]))
    if node[0] in ("INTEGER", "STRING"):
        return node
    return (node[0], resolve(node[1], table), resolve(node[2], table))


class Gen:
    def __init__(self):
        self.ops, self.n_mem, self.free, self.consts, self.labels = [], 0, [], [], {}

    def add(self, op, p1=0, p2=0, p3=0, p4=""):
        self.ops.append([op, p1, p2, p3, p4])
        return len(self.ops) - 1

    def new_reg(self):
        self.n_mem += 1
        return self.n_mem

    def code_column(self, node, reg):
        if node[2] < 0:
            self.add("Rowid", node[1], reg)
        else:
            self.add("Column", node[1], node[2], reg)

    def if_false(self, node, label):
        """조건이 거짓이면 label 로 뛰는 코드. AND 는 양쪽을 차례로 검사한다."""
        if node[0] == "AND":
            self.if_false(node[1], label)
            self.if_false(node[2], label)
            return
        left = self.free.pop() if self.free else self.new_reg()      # 임시 레지스터
        self.code_column(node[1], left)
        right = self.new_reg()                                      # 상수는 루프 밖에서 한 번만 싣는다
        self.consts.append((node[2], right))
        self.add({"EQ": "Ne", "NE": "Eq"}[node[0]], right, label, left)
        self.free.append(left)

    def select(self, q):
        t = SCHEMA[q["table"]]
        where = resolve(q["where"], q["table"])
        cols = [resolve(("ID", c), q["table"]) for c in q["cols"]]
        init = self.add("Init")
        self.add("OpenRead", 0, t["root"], 0)
        rewind = self.add("Rewind", 0, "end")
        top = len(self.ops)
        self.if_false(where, "next")
        base = self.n_mem + 1
        for c in cols:
            self.code_column(c, self.new_reg())
        self.add("ResultRow", base, len(cols))
        self.labels["next"] = self.add("Next", 0, top)
        self.labels["end"] = self.add("Halt")
        self.ops[init][2] = self.add("Transaction", 0, 0, SCHEMA_COOKIE)
        for node, reg in self.consts:
            if node[0] == "INTEGER":
                self.add("Integer", node[1], reg)
            else:
                self.add("String8", 0, reg, 0, node[1])
        self.add("Goto", 0, init + 1)
        for op in self.ops:                                         # 레이블을 주소로 바꾼다
            if isinstance(op[2], str):
                op[2] = self.labels[op[2]]
        return [tuple(op) for op in self.ops]


def show(prog):
    print("addr  opcode        p1   p2   p3  p4")
    for addr, (op, p1, p2, p3, p4) in enumerate(prog):
        print(f"{addr:>4}  {op:<12} {p1:>3}  {p2:>3}  {p3:>3}  {p4}")


EXPECT = [("Init", 0, 12, 0), ("OpenRead", 0, 3, 0), ("Rewind", 0, 11, 0), ("Column", 0, 2, 1), ("Ne", 2, 10, 1),
          ("Column", 0, 1, 1), ("Eq", 3, 10, 1), ("Rowid", 0, 4, 0), ("Column", 0, 1, 5), ("ResultRow", 4, 2, 0),
          ("Next", 0, 3, 0), ("Halt", 0, 0, 0), ("Transaction", 0, 0, 3), ("Integer", 2, 2, 0),
          ("String8", 0, 3, 0), ("Goto", 0, 1, 0)]
print("해석 결과:", resolve(QUERY["where"], "u"))
prog = Gen().select(QUERY)
show(prog)
assert [p[:4] for p in prog] == EXPECT

one = Gen().select({"cols": ["name"], "table": "u", "where": ("EQ", ("ID", "tid"), ("INTEGER", 2))})
assert [p[:4] for p in one] == [("Init", 0, 9, 0), ("OpenRead", 0, 3, 0), ("Rewind", 0, 8, 0), ("Column", 0, 2, 1),
                                ("Ne", 2, 7, 1), ("Column", 0, 1, 3), ("ResultRow", 3, 1, 0), ("Next", 0, 3, 0),
                                ("Halt", 0, 0, 0), ("Transaction", 0, 0, 3), ("Integer", 2, 2, 0), ("Goto", 0, 1, 0)]
try:
    resolve(("EQ", ("ID", "nosuch"), ("INTEGER", 1)), "u")
    raise AssertionError("해석 오류가 나와야 한다")
except NameError as e:
    print("오류 예:", e)
print(f"PASS 명령어 {len(prog)}개, 레지스터 {max(p[3] for p in prog if p[0] == 'Column')}개 — EXPLAIN 출력과 일치")
