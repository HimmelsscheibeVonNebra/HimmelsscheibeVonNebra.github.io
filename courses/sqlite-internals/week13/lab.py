# 13주차 실습: 가상 테이블 모형 — generate_series 를 커서 메서드 표로 구현한다 (ext/misc/series.c 를 줄인 것)
# 아래 PROGRAM 은 SQLite 3.54.1 이 SELECT value FROM generate_series(1,10,3) 에 내놓은 EXPLAIN 출력이다.
PROGRAM = [("Init", 0, 12, 0), ("VOpen", 0, 0, 0), ("Integer", 1, 3, 0), ("Integer", 10, 4, 0),
           ("Integer", 3, 5, 0), ("Integer", 7, 1, 0), ("Integer", 3, 2, 0), ("VFilter", 0, 11, 1),
           ("VColumn", 0, 0, 6), ("ResultRow", 6, 1, 0), ("VNext", 0, 8, 0), ("Halt", 0, 0, 0),
           ("Transaction", 0, 0, 0), ("Goto", 0, 1, 0)]
COLUMNS = ["value", "start", "stop", "step"]          # start, stop, step 은 숨은 컬럼(함수 인수)
calls = []                                            # 불린 메서드 기록


class SeriesModule:
    """sqlite3_module 의 메서드 가운데 읽기에 쓰는 것들."""

    def x_best_index(self, usable):
        """usable: 등치 제약이 걸린 숨은 컬럼 이름들. (idxNum, 추정 비용, 추정 행 수)를 돌려준다."""
        idx_num = sum(bit for name, bit in (("start", 1), ("stop", 2), ("step", 4)) if name in usable)
        if not idx_num & 1:
            raise ValueError('first argument to "generate_series()" missing or unusable')
        if idx_num & 3 == 3:
            return idx_num, 2 - (1 if idx_num & 4 else 0), 1000
        return idx_num, None, 2147483647               # 끝이 없으면 아주 비싸게 보이게 한다

    def x_open(self):
        calls.append("xOpen")
        return {"value": 0, "start": 0, "stop": 0, "step": 1, "rowid": 0}

    def x_filter(self, cur, idx_num, args):
        calls.append("xFilter")
        args = list(args)
        for name, bit in (("start", 1), ("stop", 2), ("step", 4)):
            if idx_num & bit:
                cur[name] = args.pop(0)
        cur["value"], cur["rowid"] = cur["start"], 1

    def x_eof(self, cur):
        calls.append("xEof")
        return cur["value"] > cur["stop"]

    def x_next(self, cur):
        calls.append("xNext")
        cur["value"] += cur["step"]
        cur["rowid"] += 1

    def x_column(self, cur, i):
        calls.append("xColumn")
        return cur[COLUMNS[i]]


def run(program, module):
    reg, cursors, rows, pc = {}, {}, [], 0
    while True:
        op, p1, p2, p3 = program[pc]
        pc += 1
        if op in ("Init", "Goto"):
            pc = p2
        elif op == "Integer":
            reg[p2] = p1
        elif op == "VOpen":
            cursors[p1] = module.x_open()
        elif op == "VFilter":                          # r[P3]=idxNum, r[P3+1]=인수 개수, 그 뒤가 인수
            argc = reg[p3 + 1]
            module.x_filter(cursors[p1], reg[p3], [reg[p3 + 2 + k] for k in range(argc)])
            if module.x_eof(cursors[p1]):
                pc = p2
        elif op == "VColumn":
            reg[p3] = module.x_column(cursors[p1], p2)
        elif op == "ResultRow":
            rows.append(reg[p1])
            print(f"행 {len(rows)}: value={reg[p1]}  지금까지 호출 {len(calls)}회")
        elif op == "VNext":
            module.x_next(cursors[p1])
            if not module.x_eof(cursors[p1]):
                pc = p2
        elif op == "Halt":
            return rows


series = SeriesModule()
print("xBestIndex 협상:")
for usable in (["start", "stop", "step"], ["start", "stop"], ["start"]):
    print(f"  제약 {usable} -> (idxNum, 비용, 행 수) = {series.x_best_index(usable)}")
rows = run(PROGRAM, series)
count = {name: calls.count(name) for name in ("xOpen", "xFilter", "xEof", "xNext", "xColumn")}
print("메서드 호출 수:", count)

assert series.x_best_index(["start", "stop", "step"]) == (7, 1, 1000) and PROGRAM[5][1] == 7
assert series.x_best_index(["start", "stop"]) == (3, 2, 1000)
assert rows == [1, 4, 7, 10]
assert count == {"xOpen": 1, "xFilter": 1, "xEof": 5, "xNext": 4, "xColumn": 4}
try:
    series.x_best_index(["stop"])
    raise AssertionError("start 가 없으면 거절해야 한다")
except ValueError as e:
    print("거절:", e)
print(f"PASS generate_series(1,10,3) = {rows}, B-트리 없이 메서드 {len(calls)}회 호출로 4행")
