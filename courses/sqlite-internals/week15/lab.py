# 15주차 실습: 종합 — SQL 문장 몇 개가 페이지 캐시를 거쳐 파일 읽기·쓰기 몇 번이 되는가
# 위 계층은 "rowid 로 한 행 찾기 = 루트 -> 내부 -> 리프 세 페이지"로 줄이고, 페이지 캐시(LRU + 더티)를 모형으로 만든다.
from collections import OrderedDict

CACHE_SIZE = 4
PATH = {1: [2, 3, 5], 2: [2, 3, 6], 3: [2, 4, 7], 4: [2, 4, 8]}      # rowid -> B-트리에서 지나는 페이지
WORKLOAD = [("SELECT", 1), ("SELECT", 2), ("UPDATE", 3), ("SELECT", 1), ("UPDATE", 4), ("SELECT", 3), ("COMMIT", 0)]


class Pager:
    def __init__(self, size):
        self.size, self.cache = size, OrderedDict()          # pgno -> dirty 여부. 앞쪽이 가장 오래 안 쓴 것
        self.stat = {"hit": 0, "xRead": 0, "xWrite": 0, "spill": 0}

    def get(self, pgno):
        if pgno in self.cache:
            self.stat["hit"] += 1
            self.cache.move_to_end(pgno)
            return
        if len(self.cache) >= self.size:
            self.evict()
        self.stat["xRead"] += 1                              # 캐시에 없으면 VFS 의 xRead 까지 내려간다
        self.cache[pgno] = False

    def evict(self):
        victim = next((p for p, dirty in self.cache.items() if not dirty), None)   # 깨끗한 것 중 가장 오래된 것
        if victim is None:                                   # 전부 더티: 가장 오래된 것을 먼저 써서 비운다
            victim = next(iter(self.cache))
            self.stat["xWrite"] += 1
            self.stat["spill"] += 1
        del self.cache[victim]

    def write(self, pgno):
        self.get(pgno)
        self.cache[pgno] = True                              # 더티 표시: 커밋 때 써야 하는 페이지

    def commit(self):
        for pgno in sorted(p for p, dirty in self.cache.items() if dirty):
            self.stat["xWrite"] += 1
            self.cache[pgno] = False


def run(size, trace=False):
    pager = Pager(size)
    for kind, rowid in WORKLOAD:
        before = dict(pager.stat)
        if kind == "COMMIT":
            pager.commit()
        else:
            for pgno in PATH[rowid][:-1]:
                pager.get(pgno)
            (pager.write if kind == "UPDATE" else pager.get)(PATH[rowid][-1])
        if trace:
            delta = {k: pager.stat[k] - before[k] for k in ("hit", "xRead", "xWrite")}
            cache = " ".join(f"{p}{'*' if d else ''}" for p, d in pager.cache.items())
            print(f"{kind:<7}{rowid or '':<3} 적중 {delta['hit']} 읽기 {delta['xRead']} 쓰기 {delta['xWrite']}   캐시(오래된 순, *=더티): {cache}")
    return pager.stat


print(f"캐시 {CACHE_SIZE}쪽")
stat = run(CACHE_SIZE, trace=True)
print("합계:", stat)
print(f"{'캐시 크기':>6} {'적중':>4} {'xRead':>6} {'xWrite':>7} {'밀어내기 쓰기':>8}")
table = {}
for size in (3, 4, 6, 8):
    table[size] = run(size)
    s = table[size]
    print(f"{size:>8} {s['hit']:>6} {s['xRead']:>6} {s['xWrite']:>7} {s['spill']:>10}")

tiny = Pager(2)                                              # 깨끗한 페이지가 하나도 없을 때
tiny.write(5)
tiny.write(6)
tiny.get(7)
print("캐시 2쪽이 모두 더티일 때 7번 요청:", tiny.stat, "캐시", list(tiny.cache.items()))
assert tiny.stat == {"hit": 0, "xRead": 3, "xWrite": 1, "spill": 1} and list(tiny.cache.items()) == [(6, True), (7, False)]

requests = sum(len(PATH[r]) for k, r in WORKLOAD if k != "COMMIT")
assert all(s["hit"] + s["xRead"] == requests == 18 for s in table.values())
assert table[8] == {"hit": 11, "xRead": 7, "xWrite": 2, "spill": 0}       # 서로 다른 페이지 7쪽을 한 번씩만 읽는다
assert table[3]["xRead"] > table[4]["xRead"] > table[8]["xRead"]
assert stat == table[4] and all(s["xWrite"] >= 2 for s in table.values())
print(f"PASS 페이지 요청 {requests}건: 캐시 {CACHE_SIZE}쪽이면 xRead {stat['xRead']}번, 8쪽이면 {table[8]['xRead']}번. 더티 2쪽은 커밋 때 쓴다")
