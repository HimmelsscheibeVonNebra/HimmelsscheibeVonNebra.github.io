# 7주차 실습: VDBE 모형 — 레지스터 머신으로 바이트코드를 실행하고 명령어를 추적한다
# 프로그램은 SQLite 3.54.1 이 sample.db 에서 내놓은 EXPLAIN 출력(p4, p5 생략) 그대로다.
TABLES = {2: [(1, [None, "hello"]), (2, [None, "world"]), (3, [None, "dbeaver"])],      # t (rowid, 레코드)
          3: [(100, [None, "alpha", 1]), (101, [None, "beta", 2]), (102, [None, "gamma", 3])]}   # u

SEEK = [("Init", 0, 7, 0), ("OpenRead", 0, 2, 0), ("Integer", 2, 1, 0), ("SeekRowid", 0, 6, 1),
        ("Column", 0, 1, 2), ("ResultRow", 2, 1, 0), ("Halt", 0, 0, 0), ("Transaction", 0, 0, 3),
        ("Goto", 0, 1, 0)]                                   # SELECT b FROM t WHERE a = 2
SCAN = [("Init", 0, 9, 0), ("OpenRead", 0, 3, 0), ("Rewind", 0, 8, 0), ("Column", 0, 2, 1), ("Ne", 2, 7, 1),
        ("Column", 0, 1, 3), ("ResultRow", 3, 1, 0), ("Next", 0, 3, 0), ("Halt", 0, 0, 0),
        ("Transaction", 0, 0, 3), ("Integer", 2, 2, 0), ("Goto", 0, 1, 0)]   # SELECT name FROM u WHERE tid = 2


def run(program, trace=True):
    reg, cursors, rows, pc, steps = {}, {}, [], 0, 0
    while True:
        op, p1, p2, p3 = program[pc]
        steps += 1
        here, pc = pc, pc + 1                    # 기본은 다음 명령어. 점프 명령어만 pc 를 바꾼다
        if op in ("Init", "Goto"):
            pc = p2
        elif op == "Transaction":
            pass                                 # 모형에서는 읽기 트랜잭션 시작을 표시만 한다
        elif op == "OpenRead":
            cursors[p1] = {"root": p2, "pos": None}
        elif op == "Integer":
            reg[p2] = p1
        elif op == "Rewind":                     # 첫 행으로. 비어 있으면 P2 로
            cursors[p1]["pos"] = 0
            if not TABLES[cursors[p1]["root"]]:
                pc = p2
        elif op == "SeekRowid":                  # rowid == r[P3] 인 행으로. 없으면 P2 로
            table = TABLES[cursors[p1]["root"]]
            hit = [i for i, (rowid, _) in enumerate(table) if rowid == reg[p3]]
            if hit:
                cursors[p1]["pos"] = hit[0]
            else:
                pc = p2
        elif op == "Column":                     # r[P3] = 커서 P1 의 P2 번 컬럼
            reg[p3] = TABLES[cursors[p1]["root"]][cursors[p1]["pos"]][1][p2]
        elif op == "Rowid":
            reg[p2] = TABLES[cursors[p1]["root"]][cursors[p1]["pos"]][0]
        elif op == "Ne":                         # r[P3] != r[P1] 이면 P2 로
            if reg[p3] != reg[p1]:
                pc = p2
        elif op == "ResultRow":                  # r[P1..P1+P2-1] 을 한 행으로 내보낸다 (SQLITE_ROW)
            rows.append(tuple(reg[p1 + k] for k in range(p2)))
        elif op == "Next":                       # 다음 행이 있으면 P2 로
            cursors[p1]["pos"] += 1
            if cursors[p1]["pos"] < len(TABLES[cursors[p1]["root"]]):
                pc = p2
        elif op == "Halt":
            if trace:
                print(f"{steps:>4} {here:>4}  {op:<11} {p1:>3} {p2:>3} {p3:>3}   끝 (SQLITE_DONE)")
            return rows, steps
        else:
            raise ValueError(f"모르는 명령어 {op}")
        if trace:
            print(f"{steps:>4} {here:>4}  {op:<11} {p1:>3} {p2:>3} {p3:>3}   다음 pc={pc:<2} r={reg}")


print("== SELECT b FROM t WHERE a = 2  (SeekRowid)")
print("단계 addr  opcode       p1  p2  p3")
rows1, steps1 = run(SEEK)
print("== SELECT name FROM u WHERE tid = 2  (전체 스캔)")
print("단계 addr  opcode       p1  p2  p3")
rows2, steps2 = run(SCAN)
print("결과:", rows1, rows2, " 실행한 명령어 수:", steps1, steps2)

assert rows1 == [("world",)] and steps1 == 9
assert rows2 == [("beta",)] and steps2 == 18
SEEK[2] = ("Integer", 9, 1, 0)                   # 없는 rowid: SeekRowid 가 바로 Halt 로 뛴다
assert run(SEEK, trace=False) == ([], 7)
print(f"PASS SeekRowid 경로 {steps1}단계, 전체 스캔 경로 {steps2}단계. 각각 한 행을 내보냈다")
