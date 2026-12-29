# 14주차 · 엄격한 2PL 잠금 관리자와 대기 그래프, 타임스탬프 순서, MVCC 스냅숏 가시성
REQUESTS = [                                              # (트랜잭션, 잠금 종류, 항목) — 도착 순서
    ("T1", "S", "A"), ("T2", "S", "A"), ("T2", "X", "B"), ("T3", "S", "C"),
    ("T1", "X", "B"), ("T2", "X", "A"), ("T3", "X", "A"),
]
TS_OPS = [(2, "r", "A"), (1, "w", "A"), (3, "w", "A"), (2, "r", "A")]   # (타임스탬프, 연산, 항목)
VERSIONS = [(100, 0), (150, 10), (180, 20), (999, None)]  # A 의 버전 (값, 커밋 시각) — None 은 커밋 전
SNAPSHOTS = [5, 15, 25]


class LockManager:
    def __init__(self):
        self.held = {}                                    # 항목 -> {트랜잭션: 종류}
        self.waits = {}                                   # 기다리는 쪽 -> (종류, 항목, 막고 있는 쪽들)

    def request(self, txn, mode, item):
        holders = self.held.setdefault(item, {})
        blockers = {t for t, m in holders.items() if t != txn and "X" in (mode, m)}   # S 와 S 만 양립한다
        if blockers:
            self.waits[txn] = (mode, item, blockers)
            return "대기 ← " + ", ".join(sorted(blockers))
        self.waits.pop(txn, None)
        holders[txn] = "X" if "X" in (mode, holders.get(txn)) else "S"
        return "획득"

    def find_cycle(self):                                 # 대기 그래프(기다리는 쪽 → 막는 쪽)의 사이클
        def walk(path):
            for nxt in sorted(self.waits.get(path[-1], ((), (), ()))[2]):
                if nxt == path[0]:
                    return path
                found = None if nxt in path else walk(path + [nxt])
                if found:
                    return found
        return next((c for c in map(lambda t: walk([t]), sorted(self.waits)) if c), None)

    def release_all(self, txn):                           # 커밋·철회 때 한꺼번에 푼다 (엄격한 2PL)
        for holders in self.held.values():
            holders.pop(txn, None)
        self.waits.pop(txn, None)
        return [(t, self.request(t, m, i)) for t, (m, i, _) in sorted(self.waits.items())]   # 대기자 재시도


lm, log = LockManager(), []
print("요청       결과")
for txn, mode, item in REQUESTS:
    log.append(lm.request(txn, mode, item))
    print(f"{txn} {mode}({item})   {log[-1]}")
    cycle = lm.find_cycle()
    if cycle:
        victim = max(cycle)                               # 가장 늦게 시작한(번호가 큰) 트랜잭션을 희생시킨다
        retried = lm.release_all(victim)
        print(f"  교착 {' → '.join(cycle + cycle[:1])}: {victim} 철회, 재시도 {retried}")
        log.append((cycle, victim, retried))
assert log[:6] == ["획득", "획득", "획득", "획득", "대기 ← T2", "대기 ← T1"]
assert log[6] == (["T1", "T2"], "T2", [("T1", "획득")]) and log[7] == "대기 ← T1"
assert lm.held["B"] == {"T1": "X"} and lm.find_cycle() is None
print("  T1 커밋 뒤 재시도:", lm.release_all("T1"))
assert lm.held["A"] == {"T3": "X"}

rts, wts, verdicts = {}, {}, []                           # 기본 타임스탬프 순서: 늦게 온 과거의 연산을 거부한다
for ts, op, item in TS_OPS:
    ok = ts >= wts.get(item, 0) and (op == "r" or ts >= rts.get(item, 0))
    if ok and op == "r":
        rts[item] = max(rts.get(item, 0), ts)
    elif ok:
        wts[item] = ts
    verdicts.append("허용" if ok else "거부(철회)")
    print(f"TS {ts} {op}({item}): {verdicts[-1]}   RTS={rts.get(item, 0)} WTS={wts.get(item, 0)}")
assert verdicts == ["허용", "거부(철회)", "허용", "거부(철회)"]


def visible(versions, snapshot):                          # 스냅숏 시각까지 커밋된 버전 가운데 가장 새 것
    return max((v for v in versions if v[1] is not None and v[1] <= snapshot), key=lambda v: v[1])[0]


seen = [visible(VERSIONS, s) for s in SNAPSHOTS]
print("스냅숏 시각", SNAPSHOTS, "의 읽기:", seen)
assert seen == [100, 150, 180]                            # 커밋 안 된 999 는 다른 트랜잭션에 보이지 않는다
print("PASS T1⇄T2 교착에서 T2 를 철회했고, 스냅숏 5·15·25 는 100·150·180 을 읽는다")
