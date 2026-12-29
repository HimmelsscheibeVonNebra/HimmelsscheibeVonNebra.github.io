# 7주차: 볼케이노(반복자) 모형 — 모든 노드가 next() 한 번에 튜플 하나를 돌려준다
CUSTOMERS = [(1, "김"), (2, "이"), (3, "박"), (4, "최")]                       # (id, 이름)
ORDERS = [(101, 2), (102, 4), (103, 2), (104, 1), (105, 9), (106, 4)]          # (주문, 고객 id)

class SeqScan:
    def __init__(self, rows):
        self.rows, self.pos, self.calls = rows, 0, 0
    def rescan(self):                 # ExecReScan: 처음부터 다시 읽게 한다
        self.pos = 0
    def next(self):                   # ExecProcNode: 튜플 하나 또는 None(끝)
        self.calls += 1
        if self.pos < len(self.rows):
            self.pos += 1
            return self.rows[self.pos - 1]
        return None

class NestLoop:                       # 바깥 튜플마다 안쪽을 처음부터 다시 훑는다
    def __init__(self, outer, inner, okey, ikey):
        self.outer, self.inner, self.okey, self.ikey = outer, inner, okey, ikey
        self.cur, self.compares, self.rescans = None, 0, 0
    def next(self):
        while True:
            if self.cur is None:
                self.cur = self.outer.next()
                if self.cur is None:
                    return None
                self.inner.rescan()
                self.rescans += 1
            row = self.inner.next()
            if row is None:
                self.cur = None
                continue
            self.compares += 1
            if self.cur[self.okey] == row[self.ikey]:
                return self.cur + row

class HashJoin:                       # 첫 next() 에서 안쪽을 한 번 읽어 해시 테이블을 만든다
    def __init__(self, outer, inner, okey, ikey):
        self.outer, self.inner, self.okey, self.ikey = outer, inner, okey, ikey
        self.table, self.pending, self.probes = None, [], 0
    def next(self):
        if self.table is None:
            self.table = {}
            while (row := self.inner.next()) is not None:
                self.table.setdefault(row[self.ikey], []).append(row)
        while not self.pending:
            cur = self.outer.next()
            if cur is None:
                return None
            self.probes += 1
            self.pending = [cur + row for row in self.table.get(cur[self.okey], [])]
        return self.pending.pop(0)

def run(node):                        # ExecutePlan: 끝날 때까지 루트 노드의 next() 를 부른다
    out = []
    while (row := node.next()) is not None:
        out.append(row)
    return out

nl = NestLoop(SeqScan(ORDERS), SeqScan(CUSTOMERS), 1, 0)
hj = HashJoin(SeqScan(ORDERS), SeqScan(CUSTOMERS), 1, 0)
nl_rows, hj_rows = run(nl), run(hj)
print("조인 결과:", [(o, name) for o, _, _, name in nl_rows])
print("노드       바깥 next  안쪽 next  비교·탐침  안쪽 재시작")
print(f"NestLoop   {nl.outer.calls:9d} {nl.inner.calls:10d} {nl.compares:10d} {nl.rescans:11d}")
print(f"HashJoin   {hj.outer.calls:9d} {hj.inner.calls:10d} {hj.probes:10d} {0:11d}")
assert nl_rows == hj_rows and len(nl_rows) == 5
assert (nl.compares, nl.rescans, nl.inner.calls) == (24, 6, 30)
assert (hj.probes, hj.inner.calls, len(hj.table)) == (6, 5, 4)
print("PASS 결과 5행 동일 · NestLoop 비교 24번(6×4) · HashJoin 적재 4행 + 탐침 6번")
