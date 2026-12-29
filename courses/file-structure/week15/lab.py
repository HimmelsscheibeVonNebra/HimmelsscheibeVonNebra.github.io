# 15주차 · 장애, 원자성·지속성, 로그 레코드, 선행 기록(WAL)
INITIAL = {"A": 10, "B": 5}         # 디스크에 있는 데이터 페이지의 값


class Store:
    def __init__(self, wal=True):
        self.wal = wal
        self.disk = dict(INITIAL)   # 안정 저장소의 데이터 페이지
        self.buffer = {}            # 메모리: 페이지 -> (값, 그 페이지를 마지막으로 바꾼 LSN)
        self.log = []               # 메모리의 로그 꼬리까지 포함한 전체 로그
        self.flushed = 0            # 안정 저장소에 기록된 로그 레코드 수 (= 마지막으로 안전한 LSN)

    def update(self, tx, page, new):
        old = self.buffer.get(page, (self.disk[page], 0))[0]
        self.log.append((len(self.log) + 1, tx, page, old, new))   # (LSN, 트랜잭션, 페이지, 이전 값, 새 값)
        self.buffer[page] = (new, len(self.log))

    def commit(self, tx):
        self.log.append((len(self.log) + 1, tx, "확정", None, None))
        self.flushed = len(self.log)        # 확정 레코드까지 로그를 안정 저장소에 쓴다

    def flush_page(self, page):
        value, page_lsn = self.buffer[page]
        if self.wal:                        # 선행 기록: 페이지보다 관련 로그가 먼저
            self.flushed = max(self.flushed, page_lsn)
        self.disk[page] = value

    def crash(self):                        # 메모리의 버퍼와 로그 꼬리를 잃는다
        self.buffer, self.log = {}, self.log[:self.flushed]

    def explained(self):                    # 디스크의 모든 값에 근거(초기값 또는 로그의 새 값)가 있는가
        return all(v == INITIAL[p] or any(r[2] == p and r[4] == v for r in self.log)
                   for p, v in self.disk.items())


def scenario(wal):
    s = Store(wal)
    s.update("T1", "A", 20)
    s.commit("T1")                  # T1 확정: 로그만 안전하고 A 페이지는 아직 메모리에 있다
    s.update("T2", "B", 7)
    s.flush_page("B")               # T2 확정 전에 B 페이지가 디스크로 나간다
    s.crash()
    return s


for wal in (True, False):
    s = scenario(wal)
    print(f"선행 기록 {'지킴' if wal else '어김'}: 장애 뒤 디스크 {s.disk}")
    for record in s.log:
        print("   남은 로그", record)
    committed = {r[1] for r in s.log if r[2] == "확정"}
    losers = {r[1] for r in s.log} - committed
    print(f"   확정 {sorted(committed)}, 미완료 {sorted(losers)}, 디스크 값의 근거가 모두 있는가: {s.explained()}")

good, bad = scenario(True), scenario(False)
assert good.disk == bad.disk == {"A": 10, "B": 7}       # 디스크 상태는 같지만
assert len(good.log) == 3 and good.explained()          # 로그가 있으면 B=7 을 5로 되돌릴 수 있고
assert len(bad.log) == 2 and not bad.explained()        # 없으면 B=7 이 어디서 왔는지 알 수 없다
assert good.log[0] == (1, "T1", "A", 10, 20)            # 확정된 T1 의 변경은 로그로 다시 만들 수 있다
print("PASS 선행 기록을 지킬 때만 장애 뒤의 디스크 상태를 로그로 설명할 수 있음")
